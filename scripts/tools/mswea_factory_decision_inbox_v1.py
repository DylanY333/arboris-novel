#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Tuple


SEVERITY_ORDER = {"POLICY_REQUIRED": 0, "FAIL": 1, "BLOCKED": 2}


@dataclass(frozen=True)
class DecisionItem:
    project_id: str
    severity: str
    reason: str
    suggested_next_step: str
    evidence_refs: Tuple[str, ...]


def _load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_factory_status_md(path: Path) -> dict:
    if not path.exists():
        return {}
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#") or line.startswith("Project"):
            continue
        parts = line.split()
        if len(parts) >= 3:
            rows[parts[0]] = (parts[1], parts[2])
    return rows


def _parse_factory_dashboard_v2_json(path: Path) -> dict:
    if not path.exists():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = {}
    for row in payload.get("summary", []):
        project_id = row.get("project_id")
        status = row.get("status")
        reason = row.get("reason")
        if project_id and status and reason:
            rows[str(project_id)] = (str(status), str(reason))
    return rows


def _rel_path(factory_root: Path, path: Path) -> Optional[str]:
    try:
        return str(path.relative_to(factory_root))
    except ValueError:
        return None


def _collect_evidence(factory_root: Path, paths: List[Path]) -> Tuple[str, ...]:
    refs = []
    for path in paths:
        rel = _rel_path(factory_root, path)
        if rel:
            refs.append(rel)
    return tuple(sorted(set(refs)))


def _local_exec_failed(artifacts_root: Path) -> Optional[Path]:
    failed_dir = artifacts_root / "mswea" / "local_exec" / "failed"
    if failed_dir.exists():
        for _ in failed_dir.rglob("*"):
            return failed_dir
    return None


def _audit_tail_has_failure(audit_path: Path) -> bool:
    if not audit_path.exists():
        return False
    lines = [line for line in audit_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for line in lines[-5:]:
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if str(payload.get("result", "")).upper() in {"FAIL", "BLOCKED"}:
            return True
    return False


def _suggest_next_step(status: str, reason: str, artifacts_root: Path, project: dict) -> str:
    if reason == "LOCAL_EXEC_FAILED":
        git_station = project.get("git_station_root", "")
        remote = project.get("remote", "")
        return (
            "python3 scripts/tools/mswea_local_exec_v1.py "
            f"--artifacts-root {artifacts_root} --git-station-root {git_station} --remote {remote}"
        )
    if status == "BLOCKED":
        return "python3 scripts/tools/mswea_factory_healthcheck_v1.py --factory-root <factory_root>"
    if status == "FAIL":
        return "python3 scripts/tools/mswea_factory_healthcheck_v1.py --factory-root <factory_root>"
    return "none"


def _severity_from_status(status: str, reason: str) -> str:
    reason_upper = reason.upper()
    if "POLICY" in reason_upper:
        return "POLICY_REQUIRED"
    if status == "FAIL":
        return "FAIL"
    return "BLOCKED"


def _choose_decision(signals: List[DecisionItem]) -> Optional[DecisionItem]:
    if not signals:
        return None
    return sorted(
        signals,
        key=lambda item: (SEVERITY_ORDER.get(item.severity, 9), item.project_id, item.reason),
    )[0]


def _build_decisions(factory_root: Path) -> List[DecisionItem]:
    registry = _load_registry(factory_root / "registry.json")
    projects = registry.get("projects", [])

    status_v1 = _parse_factory_status_md(factory_root / "dashboards" / "factory_status_v1.md")
    status_v2 = _parse_factory_dashboard_v2_json(
        factory_root / "dashboards" / "factory_dashboard_v2.json"
    )

    decisions: List[DecisionItem] = []
    for project in projects:
        project_id = str(project.get("project_id", "unknown"))
        artifacts_root = Path(str(project.get("artifacts_root", "")))
        signals: List[DecisionItem] = []

        status, reason = status_v2.get(project_id, status_v1.get(project_id, ("", "")))
        if status in {"BLOCKED", "FAIL"}:
            severity = _severity_from_status(status, reason or status)
            evidence = _collect_evidence(
                factory_root,
                [
                    factory_root / "dashboards" / "factory_status_v1.md",
                    factory_root / "dashboards" / "factory_dashboard_v2.json",
                ],
            )
            signals.append(
                DecisionItem(
                    project_id=project_id,
                    severity=severity,
                    reason=reason or status,
                    suggested_next_step=_suggest_next_step(status, reason or status, artifacts_root, project),
                    evidence_refs=evidence,
                )
            )

        failed_dir = _local_exec_failed(artifacts_root)
        if failed_dir:
            evidence = _collect_evidence(factory_root, [failed_dir])
            signals.append(
                DecisionItem(
                    project_id=project_id,
                    severity="FAIL",
                    reason="LOCAL_EXEC_FAILED",
                    suggested_next_step=_suggest_next_step(
                        "FAIL", "LOCAL_EXEC_FAILED", artifacts_root, project
                    ),
                    evidence_refs=evidence,
                )
            )

        audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
        if _audit_tail_has_failure(audit_path):
            evidence = _collect_evidence(factory_root, [audit_path])
            signals.append(
                DecisionItem(
                    project_id=project_id,
                    severity="FAIL",
                    reason="LOCAL_EXEC_AUDIT_FAIL",
                    suggested_next_step=_suggest_next_step(
                        "FAIL", "LOCAL_EXEC_AUDIT_FAIL", artifacts_root, project
                    ),
                    evidence_refs=evidence,
                )
            )

        decision = _choose_decision(signals)
        if decision:
            decisions.append(decision)

    decisions.sort(
        key=lambda item: (SEVERITY_ORDER.get(item.severity, 9), item.project_id, item.reason)
    )
    return decisions


def _render_markdown(payload: dict) -> str:
    lines = [
        "# Factory Decision Inbox v1",
        "",
        f"DECISIONS_TOTAL={payload['decisions_total']}",
        f"DECISIONS_POLICY_REQUIRED={payload['decisions_policy_required']}",
        f"DECISIONS_FAIL={payload['decisions_fail']}",
        f"DECISIONS_BLOCKED={payload['decisions_blocked']}",
        "",
        "## Items",
    ]
    if payload["items"]:
        for item in payload["items"]:
            lines.append(f"- project_id={item['project_id']} severity={item['severity']} reason={item['reason']}")
            lines.append(f"  suggested_next_step={item['suggested_next_step']}")
            lines.append(f"  evidence_refs={','.join(item['evidence_refs'])}")
    else:
        lines.append("- none")
    return "\n".join(lines) + "\n"


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory decision inbox v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()

    decisions = _build_decisions(factory_root)
    payload = {
        "schema_version": "decision_inbox_v1",
        "decisions_total": len(decisions),
        "decisions_policy_required": sum(1 for item in decisions if item.severity == "POLICY_REQUIRED"),
        "decisions_fail": sum(1 for item in decisions if item.severity == "FAIL"),
        "decisions_blocked": sum(1 for item in decisions if item.severity == "BLOCKED"),
        "items": [
            {
                "project_id": item.project_id,
                "severity": item.severity,
                "reason": item.reason,
                "suggested_next_step": item.suggested_next_step,
                "evidence_refs": list(item.evidence_refs),
            }
            for item in decisions
        ],
    }

    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    md_path = dashboards_dir / "decision_inbox_v1.md"
    json_path = dashboards_dir / "decision_inbox_v1.json"

    md_path.write_text(_render_markdown(payload), encoding="utf-8")
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
