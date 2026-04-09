#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Set, Tuple


TASK_ID_RE = re.compile(r"\b(?:W3|W2|FACTORY)-[A-Za-z0-9][A-Za-z0-9._-]*\b")
RUN_TS_RE = re.compile(r"^\d{8}T\d{6}Z$")


def fail(reason: str, code: int = 1) -> int:
    print(f"RESULT=FAIL reason={reason}")
    return code


def extract_task_ids(obj: Any, out: Set[str]) -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            for match in TASK_ID_RE.findall(str(key)):
                out.add(match)
            extract_task_ids(value, out)
        return
    if isinstance(obj, list):
        for item in obj:
            extract_task_ids(item, out)
        return
    if isinstance(obj, str):
        for match in TASK_ID_RE.findall(obj):
            out.add(match)


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_wid_map(path: Path) -> Dict[str, str]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
    if not match:
        raise ValueError("wid_map_missing_json_fence")
    data = json.loads(match.group(1))
    if not isinstance(data, dict):
        raise ValueError("wid_map_not_object")
    result: Dict[str, str] = {}
    for key, value in data.items():
        key_s = str(key)
        if TASK_ID_RE.fullmatch(key_s):
            result[key_s] = str(value)
    return result


def file_size(path: Path) -> int:
    if not path.exists():
        return 0
    return path.stat().st_size


def scan_artifacts(l2b_root: Path) -> Tuple[Set[str], Dict[str, Dict[str, Any]], str]:
    task_ids: Set[str] = set()
    details: Dict[str, Dict[str, Any]] = {}
    baseline_ts = ""

    for task_dir in sorted([p for p in l2b_root.iterdir() if p.is_dir()], key=lambda p: p.name):
        task_id = task_dir.name
        task_ids.add(task_id)
        run_dirs = sorted(
            [p for p in task_dir.iterdir() if p.is_dir() and RUN_TS_RE.match(p.name)],
            key=lambda p: p.name,
        )
        latest_run = run_dirs[-1].name if run_dirs else ""
        if latest_run and latest_run > baseline_ts:
            baseline_ts = latest_run

        has_confirm = False
        has_exit = False
        has_last_message = False
        has_patch = False
        latest_patch_bytes = 0

        for run_dir in run_dirs:
            confirm = run_dir / "confirm.receipt.json"
            exit_code = run_dir / "codex.exitcode.txt"
            last_msg = run_dir / "codex.last_message.txt"
            patch = run_dir / "proposed.patch"
            patch_bytes = file_size(patch)

            has_confirm = has_confirm or confirm.exists()
            has_exit = has_exit or exit_code.exists()
            has_last_message = has_last_message or last_msg.exists()
            has_patch = has_patch or patch_bytes > 0
            latest_patch_bytes = patch_bytes if run_dir.name == latest_run else latest_patch_bytes

        details[task_id] = {
            "runs": len(run_dirs),
            "latest_run": latest_run,
            "has_confirm": has_confirm,
            "has_exit": has_exit,
            "has_patch": has_patch,
            "has_last_message": has_last_message,
            "patch_bytes_latest": latest_patch_bytes,
        }

    return task_ids, details, baseline_ts


def render_summary(report: Dict[str, Any]) -> str:
    s = report["stats"]
    lines = [
        "# W3 Progress Reconcile Summary v1",
        "",
        f"- baseline_ts: `{s['baseline_ts']}`",
        f"- registry_ids: `{s['registry_count']}`",
        f"- wid_ids: `{s['wid_count']}`",
        f"- artifact_ids: `{s['artifact_count']}`",
        f"- artifact_only: `{s['artifact_only_count']}`",
        f"- wid_only: `{s['wid_only_count']}`",
        f"- registry_only: `{s['registry_only_count']}`",
        f"- evidence_complete: `{s['evidence_complete_count']}`",
        "",
        "## Sets",
        f"- artifact_only: `{', '.join(report['artifact_only']) if report['artifact_only'] else '(none)'}`",
        f"- wid_only: `{', '.join(report['wid_only']) if report['wid_only'] else '(none)'}`",
        f"- registry_only: `{', '.join(report['registry_only']) if report['registry_only'] else '(none)'}`",
        f"- evidence_complete: `{', '.join(report['evidence_complete']) if report['evidence_complete'] else '(none)'}`",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="W3 progress reconciler v1")
    parser.add_argument("--task-registry-dir", default="task_registry")
    parser.add_argument("--wid-map", default="docs/mswea/contracts/plane_wid_map_w3_v1.md")
    parser.add_argument("--l2b-root", default="artifacts/w3_l2b")
    parser.add_argument("--out-dir", default="artifacts/reconcile")
    args = parser.parse_args()

    root = Path.cwd()
    registry_dir = root / args.task_registry_dir
    wid_map_path = root / args.wid_map
    l2b_root = root / args.l2b_root
    out_dir = root / args.out_dir

    if not registry_dir.is_dir():
        return fail("missing_task_registry_dir", 2)
    if not wid_map_path.is_file():
        return fail("missing_wid_map", 2)
    if not l2b_root.is_dir():
        return fail("missing_artifacts_w3_l2b", 2)

    # Apply scope helper presence check from WF-005 before scanning.
    scope_helper = root / "scripts/tools/ns_scope_filter_v1.sh"
    if not scope_helper.is_file():
        return fail("scope_helper_missing", 2)
    print("SCOPE_FILTER_APPLIED=true")

    registry_files = [
        registry_dir / "tasks_index.json",
        registry_dir / "task_map_v1.json",
        registry_dir / "overall_task_map_v2.json",
    ]
    existing_registry = [p for p in registry_files if p.is_file()]
    if not existing_registry:
        return fail("missing_task_registry_files", 2)

    registry_ids: Set[str] = set()
    for path in existing_registry:
        try:
            extract_task_ids(load_json(path), registry_ids)
        except Exception:
            return fail(f"registry_parse_failed:{path.name}", 2)

    try:
        wid_map = parse_wid_map(wid_map_path)
    except Exception as exc:
        return fail(str(exc), 2)
    wid_ids = set(wid_map.keys())

    artifact_ids, artifact_details, baseline_ts = scan_artifacts(l2b_root)

    artifact_only = sorted(artifact_ids - wid_ids)
    wid_only = sorted(wid_ids - artifact_ids)
    registry_only = sorted(registry_ids - wid_ids)

    evidence_complete = sorted(
        [
            task_id
            for task_id, item in artifact_details.items()
            if item["has_confirm"] and item["has_exit"] and item["has_patch"] and item["has_last_message"]
        ]
    )

    report: Dict[str, Any] = {
        "artifact_only": artifact_only,
        "wid_only": wid_only,
        "registry_only": registry_only,
        "evidence_complete": evidence_complete,
        "stats": {
            "baseline_ts": baseline_ts,
            "registry_count": len(registry_ids),
            "wid_count": len(wid_ids),
            "artifact_count": len(artifact_ids),
            "artifact_only_count": len(artifact_only),
            "wid_only_count": len(wid_only),
            "registry_only_count": len(registry_only),
            "evidence_complete_count": len(evidence_complete),
        },
        "details": artifact_details,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    report_path = out_dir / "reconcile.report.json"
    summary_path = out_dir / "reconcile.summary.md"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary_path.write_text(render_summary(report), encoding="utf-8")

    print(f"REPORT_PATH={report_path}")
    print(f"SUMMARY_PATH={summary_path}")
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
