#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple


REQUIRED_FIELDS = (
    "project_id",
    "repo_root",
    "git_station_root",
    "artifacts_root",
    "remote",
    "default_branch",
    "status",
)
PATH_FIELDS = ("repo_root", "git_station_root", "artifacts_root")


def _fail(message: str) -> int:
    print(f"ERROR: {message}")
    return 1


def _try_lock(path: Path) -> bool:
    if path.exists():
        return False
    try:
        with path.open("x", encoding="utf-8"):
            pass
    except FileExistsError:
        return False
    except OSError:
        return False
    try:
        path.unlink()
    except OSError:
        return False
    return True


def _check_git_station_lock(git_station_root: Path) -> Tuple[bool, str]:
    git_dir = git_station_root / ".git"
    if not git_dir.exists():
        return False, "GIT_STATION_MISSING"
    index_lock = git_dir / "index.lock"
    orig_lock = git_dir / "ORIG_HEAD.lock"
    if _try_lock(index_lock) and _try_lock(orig_lock):
        return True, "OK"
    return False, "GIT_STATION_LOCK"


def _run_guard(repo_root: Path) -> Tuple[bool, str]:
    guard_path = repo_root / "scripts" / "guards" / "mswea_gov_preflight_entry_v1_run_all.sh"
    if not guard_path.exists():
        return False, "MISSING_GOV_PREFLIGHT"
    result = subprocess.run(
        [str(guard_path)],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return False, "GOV_PREFLIGHT_FAIL"
    return True, "OK"


def _parse_local_exec_output(stdout: str, returncode: int) -> Tuple[bool, str]:
    if returncode != 0:
        return False, "LOCAL_EXEC_FAIL"
    if "LOCAL_EXEC_PREFLIGHT=BLOCKED" in stdout:
        if "BLOCKED_BY_GIT_WRITE=1" in stdout:
            return False, "GIT_WRITE_LOCK"
        if "BLOCKED_BY_GIT_STATION=1" in stdout:
            return False, "GIT_STATION_LOCK"
        if "BLOCKED_BY_LOCK=1" in stdout:
            return False, "LOCAL_EXEC_LOCK"
        return False, "LOCAL_EXEC_PREFLIGHT"
    if "BLOCKED_BY_LOCK=1" in stdout:
        return False, "LOCAL_EXEC_LOCK"
    return True, "OK"


def _run_local_exec(repo_root: Path, artifacts_root: Path, git_station_root: Path, remote: str) -> Tuple[bool, str]:
    exec_path = repo_root / "scripts" / "tools" / "mswea_local_exec_v1.py"
    if not exec_path.exists():
        return False, "MISSING_LOCAL_EXEC"
    env = os.environ.copy()
    env.pop("MSWEA_LOCAL_EXEC_APPLY", None)
    result = subprocess.run(
        [
            "python3",
            str(exec_path),
            "--artifacts-root",
            str(artifacts_root),
            "--git-station-root",
            str(git_station_root),
            "--remote",
            remote,
        ],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        env=env,
    )
    return _parse_local_exec_output(result.stdout, result.returncode)


def _validate_registry(data: dict) -> None:
    if not isinstance(data, dict):
        raise ValueError("registry must be a JSON object")
    if "factory_root" not in data or "projects" not in data:
        raise ValueError("registry must include factory_root and projects")
    if not isinstance(data["projects"], list):
        raise ValueError("projects must be a list")
    for entry in data["projects"]:
        if not isinstance(entry, dict):
            raise ValueError("each project entry must be an object")
        missing = [key for key in REQUIRED_FIELDS if key not in entry]
        if missing:
            raise ValueError(f"project entry missing fields: {', '.join(missing)}")
        for key in PATH_FIELDS:
            if not Path(str(entry.get(key, ""))).is_absolute():
                raise ValueError(f"{key} must be absolute: {entry.get(key)}")


def _load_registry(path: Path) -> dict:
    if not path.exists():
        raise ValueError(f"registry not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    _validate_registry(data)
    return data


def _station_entries(entry: dict) -> List[Dict[str, str]]:
    stations = entry.get("stations")
    if isinstance(stations, list) and stations:
        normalized = []
        for station in stations:
            if not isinstance(station, dict):
                continue
            normalized.append(
                {
                    "station_id": str(station.get("station_id", "")),
                    "git_station_root": str(station.get("git_station_root", "")),
                    "remote": str(station.get("remote", "")),
                    "default_branch": str(station.get("default_branch", "")),
                    "status": str(station.get("status", "")),
                }
            )
        return normalized
    return [
        {
            "station_id": "default",
            "git_station_root": str(entry.get("git_station_root", "")),
            "remote": str(entry.get("remote", "")),
            "default_branch": str(entry.get("default_branch", "")),
            "status": str(entry.get("status", "")),
        }
    ]


def _build_rows(data: dict) -> Tuple[List[Tuple[str, str, str]], List[dict], dict]:
    rows: List[Tuple[str, str, str]] = []
    project_payloads: List[dict] = []
    station_counts = {"total": 0, "ready": 0, "blocked": 0}
    for entry in data.get("projects", []):
        repo_root = Path(entry["repo_root"])
        artifacts_root = Path(entry["artifacts_root"])
        remote = entry.get("remote", "")
        project_id = entry.get("project_id", "unknown")

        stations = _station_entries(entry)
        station_results = []
        for station in stations:
            station_root = Path(station.get("git_station_root", ""))
            ok, reason = _check_git_station_lock(station_root)
            station_status = "READY" if ok else "BLOCKED"
            station_counts["total"] += 1
            if ok:
                station_counts["ready"] += 1
            else:
                station_counts["blocked"] += 1
            station_results.append(
                {
                    "station_id": station.get("station_id", ""),
                    "git_station_root": str(station_root),
                    "status": station_status,
                    "reason": reason,
                }
            )

        ok, reason = _run_guard(repo_root)
        if not ok:
            rows.append((project_id, "BLOCKED", reason))
            project_payloads.append(
                {
                    "project_id": project_id,
                    "status": "BLOCKED",
                    "reason": reason,
                    "stations": station_results,
                }
            )
            continue

        if any(station["status"] == "BLOCKED" for station in station_results):
            rows.append((project_id, "BLOCKED", "GIT_STATION_LOCK"))
            project_payloads.append(
                {
                    "project_id": project_id,
                    "status": "BLOCKED",
                    "reason": "GIT_STATION_LOCK",
                    "stations": station_results,
                }
            )
            continue

        station_root = Path(stations[0].get("git_station_root", ""))
        ok, reason = _run_local_exec(repo_root, artifacts_root, station_root, remote)
        if not ok:
            rows.append((project_id, "BLOCKED", reason))
            project_payloads.append(
                {
                    "project_id": project_id,
                    "status": "BLOCKED",
                    "reason": reason,
                    "stations": station_results,
                }
            )
            continue

        rows.append((project_id, "READY", "OK"))
        project_payloads.append(
            {
                "project_id": project_id,
                "status": "READY",
                "reason": "OK",
                "stations": station_results,
            }
        )
    return rows, project_payloads, station_counts


def _write_dashboard(path: Path, rows: List[Tuple[str, str, str]], projects: List[dict], station_counts: dict) -> None:
    lines = ["# Factory Status v1", "", "Project        Status     Reason"]
    for project_id, status, reason in rows:
        lines.append(f"{project_id:<14} {status:<10} {reason}")
    lines.extend(
        [
            "",
            f"STATIONS_TOTAL={station_counts['total']}",
            f"STATIONS_READY={station_counts['ready']}",
            f"STATIONS_BLOCKED={station_counts['blocked']}",
            "",
            "## Stations",
        ]
    )
    for project in projects:
        lines.append(f"### {project['project_id']}")
        for station in project.get("stations", []):
            lines.append(
                f"- {station['station_id']} {station['status']} {station['reason']} {station['git_station_root']}"
            )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory healthcheck v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    registry_path = factory_root / "registry.json"
    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)

    try:
        data = _load_registry(registry_path)
    except ValueError as exc:
        return _fail(str(exc))

    rows, projects, station_counts = _build_rows(data)
    _write_dashboard(dashboards_dir / "factory_status_v1.md", rows, projects, station_counts)
    status_payload = {
        "schema_version": "factory_status_v1",
        "projects": projects,
        "stations": station_counts,
    }
    status_json = dashboards_dir / "factory_status_v1.json"
    status_json.write_text(json.dumps(status_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"STATIONS_TOTAL={station_counts['total']}")
    print(f"STATIONS_READY={station_counts['ready']}")
    print(f"STATIONS_BLOCKED={station_counts['blocked']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
