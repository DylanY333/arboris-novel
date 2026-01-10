#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional


DEFAULT_POLICY = {
    "default_interval_seconds": 900,
    "max_active_stations_per_cycle": 1,
    "station_min_gap_seconds": 60,
}


@dataclass(frozen=True)
class StationEntry:
    station_key: str
    project_id: str
    station_id: str
    git_station_root: str
    status: str


def _load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_policy(repo_root: Path) -> dict:
    path = repo_root / "docs" / "mswea" / "contracts" / "factory_station_pool_policy_v1.md"
    policy = dict(DEFAULT_POLICY)
    if not path.exists():
        return policy
    for line in path.read_text(encoding="utf-8").splitlines():
        if ":" not in line:
            continue
        key, value = [part.strip() for part in line.split(":", 1)]
        if not key or not value:
            continue
        if key in policy:
            try:
                policy[key] = int(value)
            except ValueError:
                continue
    return policy


def _station_entries(data: dict) -> List[StationEntry]:
    entries: List[StationEntry] = []
    for project in data.get("projects", []):
        if not isinstance(project, dict):
            continue
        if project.get("status") != "active":
            continue
        project_id = str(project.get("project_id", ""))
        stations = project.get("stations")
        if isinstance(stations, list) and stations:
            for station in stations:
                if not isinstance(station, dict):
                    continue
                station_id = str(station.get("station_id", ""))
                station_key = f"{project_id}:{station_id}"
                entries.append(
                    StationEntry(
                        station_key=station_key,
                        project_id=project_id,
                        station_id=station_id,
                        git_station_root=str(station.get("git_station_root", "")),
                        status=str(station.get("status", "")),
                    )
                )
        else:
            station_key = f"{project_id}:default"
            entries.append(
                StationEntry(
                    station_key=station_key,
                    project_id=project_id,
                    station_id="default",
                    git_station_root=str(project.get("git_station_root", "")),
                    status=str(project.get("status", "")),
                )
            )
    entries.sort(key=lambda item: (item.project_id, item.station_id))
    return entries


def _load_last_runs(plan_path: Path) -> Dict[str, float]:
    if not plan_path.exists():
        return {}
    payload = json.loads(plan_path.read_text(encoding="utf-8"))
    last_runs = {}
    for station in payload.get("stations", []):
        if not isinstance(station, dict):
            continue
        key = str(station.get("station_key", ""))
        last_run = station.get("last_run")
        if key and isinstance(last_run, (int, float)):
            last_runs[key] = float(last_run)
    return last_runs


def _build_plan(factory_root: Path) -> dict:
    registry = _load_registry(factory_root / "registry.json")
    repo_root = Path.cwd()
    policy = _load_policy(repo_root)
    plan_path = factory_root / "dashboards" / "station_plan_v1.json"

    stations = _station_entries(registry)
    last_runs = _load_last_runs(plan_path)
    now = time.time()
    eligible = []
    station_rows = []
    for station in stations:
        last_run = last_runs.get(station.station_key, 0.0)
        gap = now - last_run if last_run else None
        is_active = station.status == "active"
        is_gap_ok = gap is None or gap >= policy["station_min_gap_seconds"]
        is_eligible = is_active and is_gap_ok
        if is_eligible:
            eligible.append(station)
        station_rows.append(
            {
                "station_key": station.station_key,
                "project_id": station.project_id,
                "station_id": station.station_id,
                "git_station_root": station.git_station_root,
                "status": station.status,
                "last_run": last_run,
                "eligible": is_eligible,
            }
        )

    max_active = policy["max_active_stations_per_cycle"]
    planned = eligible[:max_active]
    planned_keys = {station.station_key for station in planned}
    for row in station_rows:
        if row["station_key"] in planned_keys:
            row["planned"] = True
            row["last_run"] = now
        else:
            row["planned"] = False

    payload = {
        "schema_version": "station_plan_v1",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
        "policy": policy,
        "stations_total": len(stations),
        "stations_eligible": len(eligible),
        "stations_planned": len(planned),
        "planned_station_keys": sorted(planned_keys),
        "stations": station_rows,
    }
    return payload


def _write_outputs(factory_root: Path, payload: dict) -> None:
    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    json_path = dashboards_dir / "station_plan_v1.json"
    md_path = dashboards_dir / "station_plan_v1.md"
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# Factory Station Plan v1",
        "",
        f"FACTORY_ROOT={factory_root}",
        f"STATIONS_TOTAL={payload['stations_total']}",
        f"STATIONS_ELIGIBLE={payload['stations_eligible']}",
        f"STATIONS_PLANNED={payload['stations_planned']}",
        "PLANNER_VERSION=v1",
        "PLAN_STATUS=PASS",
        "",
        "## Stations",
    ]
    for station in payload.get("stations", []):
        lines.append(
            f"- {station['station_key']} status={station['status']} eligible={int(station['eligible'])} planned={int(station['planned'])}"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory station pool planner v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    payload = _build_plan(factory_root)
    _write_outputs(factory_root, payload)

    print(f"FACTORY_ROOT={factory_root}")
    print(f"STATIONS_TOTAL={payload['stations_total']}")
    print(f"STATIONS_ELIGIBLE={payload['stations_eligible']}")
    print(f"STATIONS_PLANNED={payload['stations_planned']}")
    print("PLANNER_VERSION=v1")
    print("PLAN_STATUS=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
