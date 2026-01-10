#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple


REQUIRED_FIELDS = (
    "project_id",
    "repo_root",
    "git_station_root",
    "artifacts_root",
    "remote",
    "default_branch",
    "status",
)


def _tool_repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _prompt_value(label: str, current: Optional[str]) -> Tuple[str, bool]:
    if current:
        return current, False
    value = input(f"{label}: ").strip()
    return value, True


def _prompt_list(label: str, current: Optional[Sequence[str]]) -> Tuple[List[str], bool]:
    if current:
        return list(current), False
    value = input(f"{label} (comma-separated): ").strip()
    items = [item.strip() for item in value.split(",") if item.strip()]
    return items, True


def _ensure_absolute(value: str, label: str) -> Path:
    path = Path(value).expanduser()
    if not path.is_absolute():
        raise ValueError(f"{label} must be absolute: {value}")
    return path.resolve()


def _run_command(args: List[str], env: Optional[dict] = None) -> Tuple[int, str, str]:
    result = subprocess.run(args, capture_output=True, text=True, env=env)
    return result.returncode, result.stdout, result.stderr


def _load_registry(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "projects" not in data:
        raise ValueError("registry must be a JSON object with projects")
    if not isinstance(data["projects"], list):
        raise ValueError("projects must be a list")
    return data


def _update_project(entries: list, project: dict) -> None:
    for idx, entry in enumerate(entries):
        if entry.get("project_id") == project["project_id"]:
            entries[idx] = project
            return
    entries.append(project)


def _normalize_stations(roots: List[Path], station_ids: List[str]) -> List[dict]:
    if not roots:
        raise ValueError("at least one station_root is required")
    if station_ids and len(station_ids) != len(roots):
        raise ValueError("station_id count must match station_root count")
    if not station_ids:
        if len(roots) == 1:
            station_ids = ["default"]
        else:
            station_ids = [f"station-{idx + 1}" for idx in range(len(roots))]
    stations = []
    for station_id, root in zip(station_ids, roots):
        stations.append(
            {
                "station_id": station_id,
                "git_station_root": str(root),
            }
        )
    return stations


def _register_project(
    factory_root: Path,
    project_id: str,
    repo_root: Path,
    artifacts_root: Path,
    station_roots: List[Path],
    station_ids: List[str],
    remote: str,
    default_branch: str,
) -> Tuple[bool, str]:
    registry_path = factory_root / "registry.json"
    station_entries = _normalize_stations(station_roots, station_ids)
    use_register = len(station_entries) == 1 and station_entries[0]["station_id"] == "default"

    if use_register:
        script = _tool_repo_root() / "scripts" / "tools" / "mswea_factory_register_project_v1.py"
        if script.exists():
            code, _, stderr = _run_command(
                [
                    "python3",
                    str(script),
                    "--factory-root",
                    str(factory_root),
                    "--project-id",
                    project_id,
                    "--repo-root",
                    str(repo_root),
                    "--git-station-root",
                    str(station_roots[0]),
                    "--artifacts-root",
                    str(artifacts_root),
                    "--remote",
                    remote,
                    "--default-branch",
                    default_branch,
                ]
            )
            if code != 0:
                return False, stderr.strip() or "register tool failed"
            return True, "register tool ok"

    if not registry_path.exists():
        return False, f"registry not found: {registry_path}"
    data = _load_registry(registry_path)

    stations = []
    for entry in station_entries:
        stations.append(
            {
                "station_id": entry["station_id"],
                "git_station_root": entry["git_station_root"],
                "remote": remote,
                "default_branch": default_branch,
                "status": "active",
            }
        )

    project = {
        "project_id": project_id,
        "repo_root": str(repo_root),
        "git_station_root": str(station_roots[0]),
        "artifacts_root": str(artifacts_root),
        "remote": remote,
        "default_branch": default_branch,
        "status": "active",
        "stations": stations,
    }

    missing = [key for key in REQUIRED_FIELDS if key not in project]
    if missing:
        raise ValueError(f"project entry missing fields: {', '.join(missing)}")

    _update_project(data["projects"], project)
    registry_path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return True, "registry updated"


def _run_tool(repo_root: Path, script_name: str, factory_root: Path) -> Tuple[bool, str]:
    script = repo_root / "scripts" / "tools" / script_name
    if not script.exists():
        return False, f"missing {script_name}"
    code, _, stderr = _run_command(["python3", str(script), "--factory-root", str(factory_root)])
    return (code == 0, stderr.strip() or "ok")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory bootstrap wizard v1")
    parser.add_argument("--factory-root")
    parser.add_argument("--project-id")
    parser.add_argument("--repo-root")
    parser.add_argument("--artifacts-root")
    parser.add_argument("--remote")
    parser.add_argument("--default-branch")
    parser.add_argument("--station-root", action="append")
    parser.add_argument("--station-id", action="append")
    parser.add_argument("--init", action="store_true")
    parser.add_argument("--non-interactive", action="store_true")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    prompted = False

    if args.non_interactive:
        factory_root_value = args.factory_root
        project_id = args.project_id
        repo_root_value = args.repo_root
        artifacts_root_value = args.artifacts_root
        remote = args.remote
        default_branch = args.default_branch
        station_roots_value = args.station_root
        station_ids = args.station_id or []
    else:
        factory_root_value, did_prompt = _prompt_value("factory_root", args.factory_root)
        prompted |= did_prompt
        project_id, did_prompt = _prompt_value("project_id", args.project_id)
        prompted |= did_prompt
        repo_root_value, did_prompt = _prompt_value("repo_root", args.repo_root)
        prompted |= did_prompt
        artifacts_root_value, did_prompt = _prompt_value("artifacts_root", args.artifacts_root)
        prompted |= did_prompt
        remote, did_prompt = _prompt_value("remote", args.remote)
        prompted |= did_prompt
        default_branch, did_prompt = _prompt_value("default_branch", args.default_branch)
        prompted |= did_prompt
        station_roots_value, did_prompt = _prompt_list("station_root", args.station_root)
        prompted |= did_prompt
        station_ids, did_prompt = _prompt_list("station_id", args.station_id)
        prompted |= did_prompt

    wizard_mode = "INTERACTIVE" if prompted else "NON_INTERACTIVE"

    try:
        factory_root = _ensure_absolute(factory_root_value, "factory_root")
        repo_root = _ensure_absolute(repo_root_value, "repo_root")
        artifacts_root = _ensure_absolute(artifacts_root_value, "artifacts_root")
        station_roots = [_ensure_absolute(value, "station_root") for value in station_roots_value or []]
    except (ValueError, TypeError) as exc:
        print(f"ERROR: {exc}")
        return 1

    if not factory_root.exists():
        if not args.init:
            print(f"ERROR: factory root not found: {factory_root}")
            print(f"NEXT_STEP=python3 scripts/tools/mswea_factory_init_v1.py --root \"{factory_root}\"")
            return 1
        init_script = _tool_repo_root() / "scripts" / "tools" / "mswea_factory_init_v1.py"
        code, _, stderr = _run_command(["python3", str(init_script), "--root", str(factory_root)])
        if code != 0:
            print(f"ERROR: init failed: {stderr.strip() or 'unknown error'}")
            return 1

    try:
        registered, note = _register_project(
            factory_root=factory_root,
            project_id=project_id,
            repo_root=repo_root,
            artifacts_root=artifacts_root,
            station_roots=station_roots,
            station_ids=station_ids,
            remote=remote,
            default_branch=default_branch,
        )
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1

    result_ok = registered
    if not registered:
        print(f"WARN: register failed: {note}")

    tool_runs = [
        "mswea_factory_healthcheck_v1.py",
        "mswea_factory_dashboard_v2.py",
        "mswea_factory_decision_inbox_v1.py",
        "mswea_factory_decision_router_v1.py",
    ]
    for script_name in tool_runs:
        ok, detail = _run_tool(repo_root, script_name, factory_root)
        if not ok:
            result_ok = False
            print(f"WARN: {script_name} failed: {detail}")

    dashboard_path = factory_root / "dashboards" / "factory_dashboard_v2.md"
    decision_inbox_path = factory_root / "dashboards" / "decision_inbox_v1.md"
    router_path = factory_root / "dashboards" / "decision_router_v1.md"

    print(f"FACTORY_ROOT={factory_root}")
    print(f"WIZARD_MODE={wizard_mode}")
    print(f"PROJECT_ID={project_id}")
    print(f"STATIONS_COUNT={len(station_roots)}")
    print(f"BOOTSTRAP_RESULT={'PASS' if result_ok else 'FAIL'}")
    print(f"DASHBOARD_PATH={dashboard_path}")
    print(f"DECISION_INBOX_PATH={decision_inbox_path}")
    print(f"ROUTER_PATH={router_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
