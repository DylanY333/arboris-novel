#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Iterable, List, Optional, Tuple


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_allowlist(value: Optional[str]) -> Tuple[str, ...]:
    if not value:
        return ()
    return tuple(sorted({item.strip() for item in value.split(",") if item.strip()}))


def _station_entries(project: dict) -> List[dict]:
    stations = project.get("stations")
    if isinstance(stations, list) and stations:
        return stations
    return [
        {
            "station_id": "default",
            "git_station_root": project.get("git_station_root", ""),
            "remote": project.get("remote", ""),
            "default_branch": project.get("default_branch", ""),
            "status": project.get("status", ""),
        }
    ]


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
    plan_path = dashboards_dir / "apply_window_plan_v2.json"
    plan_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _append_audit(factory_root: Path, payload: dict) -> None:
    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    audit_path = dashboards_dir / "apply_window_audit_v2.jsonl"
    with audit_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload) + "\n")


def _match_allowlist(station: dict, allowlist: Tuple[str, ...]) -> bool:
    if not allowlist:
        return False
    station_id = str(station.get("station_id", ""))
    station_root = str(station.get("git_station_root", ""))
    return station_id in allowlist or station_root in allowlist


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

    stations_targeted: List[dict] = []
    audit_entries: List[dict] = []

    if not project:
        reason = "PROJECT_NOT_FOUND"
    elif apply_window != "1":
        reason = "APPLY_WINDOW_CLOSED"
    elif not allowlist:
        reason = "ALLOWLIST_EMPTY"
    else:
        stations = _station_entries(project)
        for station in stations:
            if station.get("status") != "active":
                continue
            if _match_allowlist(station, allowlist):
                stations_targeted.append(station)
        if not stations_targeted:
            reason = "STATION_NOT_ALLOWLISTED"
        else:
            plan_status = "READY"
            reason = "ALLOWLIST_OK"

    if run_apply and plan_status == "READY":
        plan_status = "RAN"
        for station in stations_targeted:
            repo_root = Path(str(project.get("repo_root", "")))
            artifacts_root = Path(str(project.get("artifacts_root", "")))
            git_station_root = str(station.get("git_station_root", ""))
            remote = str(station.get("remote", ""))
            rc = _run_local_exec(repo_root, artifacts_root, git_station_root, remote)
            audit_entries.append(
                {
                    "timestamp": _now_iso(),
                    "project_id": project_id,
                    "station_id": station.get("station_id", ""),
                    "mode": "RAN",
                    "result": "OK" if rc == 0 else "FAIL",
                }
            )
    else:
        for station in stations_targeted:
            audit_entries.append(
                {
                    "timestamp": _now_iso(),
                    "project_id": project_id,
                    "station_id": station.get("station_id", ""),
                    "mode": "PLAN_ONLY",
                    "result": plan_status,
                }
            )

    payload = {
        "schema_version": "apply_window_plan_v2",
        "generated_at": _now_iso(),
        "project_id": project_id,
        "apply_window": apply_window,
        "station_allowlist": list(allowlist),
        "stations_targeted": [
            {
                "station_id": station.get("station_id", ""),
                "git_station_root": station.get("git_station_root", ""),
            }
            for station in stations_targeted
        ],
        "status": plan_status,
        "reason": reason,
    }

    return payload, audit_entries


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory apply window v2")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--station-allowlist", default="")
    parser.add_argument("--run-apply", action="store_true")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    allowlist = _parse_allowlist(args.station_allowlist)
    apply_window = "1" if os.environ.get("APPLY_WINDOW") == "1" else "0"

    payload, audit_entries = _build_plan(
        factory_root=factory_root,
        project_id=args.project_id,
        allowlist=allowlist,
        apply_window=apply_window,
        run_apply=args.run_apply,
    )

    _write_plan(factory_root, payload)
    for entry in audit_entries:
        _append_audit(factory_root, entry)

    print(f"FACTORY_ROOT={factory_root}")
    print(f"APPLY_WINDOW={apply_window}")
    print(f"STATION_ALLOWLIST_COUNT={len(allowlist)}")
    print(f"STATIONS_TARGETED={len(payload['stations_targeted'])}")
    print(f"PLAN_STATUS={payload['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
