#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Iterable, Optional, Tuple


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_allowlist(value: Optional[str]) -> Tuple[str, ...]:
    if not value:
        return ()
    return tuple(sorted({item.strip() for item in value.split(",") if item.strip()}))


def _run_local_exec(repo_root: Path, artifacts_root: Path, git_station_root: str, remote: str) -> int:
    script = repo_root / "scripts" / "tools" / "mswea_local_exec_v1.py"
    env = os.environ.copy()
    env["MSWEA_LOCAL_EXEC_APPLY"] = "1"
    result = subprocess.run(
        [
            "python3",
            str(script),
            "--artifacts-root",
            str(artifacts_root),
            "--git-station-root",
            git_station_root,
            "--remote",
            remote,
        ],
        env=env,
        capture_output=True,
        text=True,
    )
    return result.returncode


def _write_plan(factory_root: Path, payload: dict) -> None:
    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    plan_path = dashboards_dir / "apply_window_plan_v1.json"
    plan_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _append_audit(factory_root: Path, payload: dict) -> None:
    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    audit_path = dashboards_dir / "apply_window_audit_v1.jsonl"
    with audit_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload) + "\n")


def _build_plan(
    factory_root: Path,
    project_id: str,
    allowlist: Tuple[str, ...],
    apply_window: str,
    run_apply: bool,
) -> dict:
    registry = _load_registry(factory_root / "registry.json")
    project = None
    for entry in registry.get("projects", []):
        if str(entry.get("project_id", "")) == project_id:
            project = entry
            break

    plan_status = "BLOCKED"
    reason = "APPLY_WINDOW_CLOSED"
    run_status = "SKIPPED"

    if not project:
        reason = "PROJECT_NOT_FOUND"
    elif apply_window != "1":
        reason = "APPLY_WINDOW_CLOSED"
    elif project_id not in allowlist:
        reason = "PROJECT_NOT_ALLOWLISTED"
    else:
        plan_status = "READY"
        reason = "ALLOWLIST_OK"
        if run_apply:
            repo_root = Path(str(project.get("repo_root", "")))
            artifacts_root = Path(str(project.get("artifacts_root", "")))
            git_station_root = str(project.get("git_station_root", ""))
            remote = str(project.get("remote", ""))
            rc = _run_local_exec(repo_root, artifacts_root, git_station_root, remote)
            plan_status = "RAN"
            run_status = "OK" if rc == 0 else "FAIL"

    payload = {
        "schema_version": "apply_window_plan_v1",
        "generated_at": _now_iso(),
        "project_id": project_id,
        "apply_window": apply_window,
        "allowlist": list(allowlist),
        "run_apply": run_apply,
        "status": plan_status,
        "reason": reason,
        "run_status": run_status,
    }
    return payload


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory apply window v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--allowlist", default="")
    parser.add_argument("--run-apply", action="store_true")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    allowlist = _parse_allowlist(args.allowlist)
    apply_window = "1" if os.environ.get("APPLY_WINDOW") == "1" else "0"

    payload = _build_plan(
        factory_root=factory_root,
        project_id=args.project_id,
        allowlist=allowlist,
        apply_window=apply_window,
        run_apply=args.run_apply,
    )

    _write_plan(factory_root, payload)
    _append_audit(factory_root, payload)

    print(f"FACTORY_ROOT={factory_root}")
    print(f"APPLY_WINDOW={apply_window}")
    print(f"PROJECT_ALLOWLIST_COUNT={len(allowlist)}")
    print(f"PLAN_STATUS={payload['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
