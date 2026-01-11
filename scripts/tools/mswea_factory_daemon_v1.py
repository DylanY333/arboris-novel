#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Iterable, List, Optional, Set, Tuple


def _load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _run_command(args: list, env: dict) -> Tuple[int, str]:
    result = subprocess.run(args, capture_output=True, text=True, env=env)
    return result.returncode, result.stdout


def _run_healthcheck(repo_root: Path, factory_root: Path, env: dict) -> Tuple[str, str]:
    script = repo_root / "scripts" / "tools" / "mswea_factory_healthcheck_v1.py"
    if not script.exists():
        return "MISSING", "missing_healthcheck"
    code, _ = _run_command(["python3", str(script), "--factory-root", str(factory_root)], env)
    return ("OK", "healthcheck_ok") if code == 0 else ("FAIL", "healthcheck_fail")


def _run_local_exec(repo_root: Path, artifacts_root: Path, git_station_root: str, remote: str, env: dict) -> Tuple[str, str]:
    script = repo_root / "scripts" / "tools" / "mswea_local_exec_v1.py"
    if not script.exists():
        return "MISSING", "missing_local_exec"
    local_env = env.copy()
    local_env.pop("MSWEA_LOCAL_EXEC_APPLY", None)
    code, _ = _run_command(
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
        local_env,
    )
    return ("OK", "local_exec_ok") if code == 0 else ("FAIL", "local_exec_fail")


def _run_weekly_report(repo_root: Path, artifacts_root: Path, env: dict) -> Tuple[str, str]:
    script = repo_root / "scripts" / "tools" / "mswea_weekly_report_v1.py"
    if not script.exists():
        return "SKIP", "weekly_report_missing"
    weekly_env = env.copy()
    weekly_env["MSWEA_ARTIFACTS_ROOT"] = str(artifacts_root)
    code, _ = _run_command(["python3", str(script)], weekly_env)
    return ("OK", "weekly_report_ok") if code == 0 else ("FAIL", "weekly_report_fail")


def _run_seal_inbox(factory_root: Path, env: dict) -> None:
    script = Path(__file__).resolve().parents[2] / "scripts" / "tools" / "mswea_factory_seal_inbox_v1.py"
    if not script.exists():
        return
    _run_command(["python3", str(script), "--factory-root", str(factory_root)], env)


def _run_seal_exec(factory_root: Path, env: dict) -> None:
    script = Path(__file__).resolve().parents[2] / "scripts" / "tools" / "mswea_factory_seal_exec_v1.py"
    if not script.exists():
        return
    _run_command(["python3", str(script), "--factory-root", str(factory_root)], env)


def _run_seal_gate(factory_root: Path, env: dict) -> None:
    script = Path(__file__).resolve().parents[2] / "scripts" / "tools" / "mswea_factory_seal_gate_orchestrator_v1.py"
    if not script.exists():
        return
    _run_command(["python3", str(script), "--factory-root", str(factory_root)], env)


def _load_station_plan(factory_root: Path) -> Set[str]:
    plan_path = factory_root / "dashboards" / "station_plan_v1.json"
    if not plan_path.exists():
        return set()
    payload = json.loads(plan_path.read_text(encoding="utf-8"))
    planned = payload.get("planned_station_keys")
    if isinstance(planned, list):
        return {str(item) for item in planned}
    return set()


def _station_entries(entry: dict) -> List[dict]:
    stations = entry.get("stations")
    if isinstance(stations, list) and stations:
        rows = []
        for station in stations:
            if not isinstance(station, dict):
                continue
            rows.append(
                {
                    "station_id": str(station.get("station_id", "")),
                    "git_station_root": str(station.get("git_station_root", "")),
                    "remote": str(station.get("remote", "")),
                    "status": str(station.get("status", "")),
                }
            )
        return rows
    return [
        {
            "station_id": "default",
            "git_station_root": str(entry.get("git_station_root", "")),
            "remote": str(entry.get("remote", "")),
            "status": str(entry.get("status", "")),
        }
    ]


def _cycle(factory_root: Path, env: dict) -> Tuple[str, int, int]:
    registry_path = factory_root / "registry.json"
    data = _load_registry(registry_path)
    projects = data.get("projects", [])
    total = len(projects)
    active_projects = [entry for entry in projects if entry.get("status") == "active"]
    active = len(active_projects)
    planned_keys = _load_station_plan(factory_root)

    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    log_path = dashboards_dir / "daemon_log_v1.jsonl"

    failures = 0
    successes = 0

    _run_seal_inbox(factory_root, env)
    _run_seal_gate(factory_root, env)
    _run_seal_exec(factory_root, env)

    for entry in active_projects:
        project_id = str(entry.get("project_id", "unknown"))
        repo_root = Path(str(entry.get("repo_root", "")))
        artifacts_root = Path(str(entry.get("artifacts_root", "")))
        stations = _station_entries(entry)

        health_status, health_note = _run_healthcheck(repo_root, factory_root, env)
        weekly_status, weekly_note = _run_weekly_report(repo_root, artifacts_root, env)

        for station in stations:
            station_id = station.get("station_id", "")
            station_key = f"{project_id}:{station_id}"
            if planned_keys and station_key not in planned_keys:
                continue
            if station.get("status") != "active":
                continue

            exec_status, exec_note = _run_local_exec(
                repo_root,
                artifacts_root,
                station.get("git_station_root", ""),
                station.get("remote", ""),
                env,
            )

            step_statuses = [health_status, exec_status, weekly_status]
            overall = "OK" if all(status == "OK" or status == "SKIP" for status in step_statuses) else "FAIL"
            if overall == "OK":
                successes += 1
            else:
                failures += 1

            payload = {
                "timestamp": _now_iso(),
                "project_id": project_id,
                "station_id": station_id,
                "healthcheck": {"status": health_status, "note": health_note},
                "local_exec": {"status": exec_status, "note": exec_note},
                "weekly_report": {"status": weekly_status, "note": weekly_note},
                "overall": overall,
            }
            with log_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(payload) + "\n")

    if active == 0:
        cycle_result = "PASS"
    elif failures == 0:
        cycle_result = "PASS"
    elif successes == 0:
        cycle_result = "FAIL"
    else:
        cycle_result = "PARTIAL"

    return cycle_result, total, active


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory daemon v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--loop", action="store_true")
    parser.add_argument("--interval-seconds", type=int, default=900)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    env = os.environ.copy()

    mode = "LOOP" if args.loop else "ONESHOT"
    interval = args.interval_seconds

    while True:
        cycle_result, total, active = _cycle(factory_root, env)
        print(f"DAEMON_MODE={mode}")
        print(f"INTERVAL_SECONDS={interval}")
        print(f"PROJECTS_TOTAL={total}")
        print(f"PROJECTS_ACTIVE={active}")
        print(f"CYCLE_RESULT={cycle_result}")
        if not args.loop:
            break
        time.sleep(interval)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
