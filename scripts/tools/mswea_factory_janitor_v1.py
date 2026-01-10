#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional


RETENTION_DAYS_DEFAULT = 90
ROLLING_SUBDIRS = ("inbox", "applied", "failed")


@dataclass(frozen=True)
class Candidate:
    path: str
    age_days: int


def _load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _find_candidates(artifacts_root: Path, retention_days: int, now: float) -> List[Candidate]:
    candidates: List[Candidate] = []
    for subdir in ROLLING_SUBDIRS:
        base = artifacts_root / "mswea" / "local_exec" / subdir
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            age_days = int((now - path.stat().st_mtime) // 86400)
            if age_days > retention_days:
                candidates.append(Candidate(path=str(path), age_days=age_days))
    candidates.sort(key=lambda item: item.path)
    return candidates


def _delete_candidates(candidates: List[Candidate]) -> int:
    deleted = 0
    for item in candidates:
        try:
            Path(item.path).unlink()
            deleted += 1
        except OSError:
            continue
    return deleted


def _write_reports(factory_root: Path, payload: dict, markdown: str) -> None:
    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    md_path = dashboards_dir / "janitor_report_v1.md"
    json_path = dashboards_dir / "janitor_report_v1.json"
    md_path.write_text(markdown, encoding="utf-8")
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _render_markdown(payload: dict) -> str:
    lines = [
        "# Factory Janitor Report v1",
        "",
        f"Generated at: {payload['generated_at']}",
        f"Mode: {payload['mode']}",
        f"Retention days: {payload['retention_days']}",
        f"Candidates: {payload['candidates_count']}",
        f"Deleted: {payload['deleted_count']}",
        "",
        "## Candidates",
    ]
    if payload["candidates"]:
        for item in payload["candidates"]:
            lines.append(f"- {item['path']} age_days={item['age_days']}")
    else:
        lines.append("- none")
    return "\n".join(lines) + "\n"


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory janitor v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--retention-days", type=int, default=RETENTION_DAYS_DEFAULT)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    retention_days = args.retention_days
    mode = "APPLY" if os.environ.get("APPLY") == "1" else "PRINT_ONLY"

    registry_path = factory_root / "registry.json"
    data = _load_registry(registry_path)
    projects = data.get("projects", [])

    now = time.time()
    candidates: List[Candidate] = []
    for entry in projects:
        artifacts_root = Path(str(entry.get("artifacts_root", "")))
        if not artifacts_root.is_absolute():
            continue
        candidates.extend(_find_candidates(artifacts_root, retention_days, now))

    deleted = _delete_candidates(candidates) if mode == "APPLY" else 0

    payload = {
        "schema_version": "janitor_report_v1",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
        "mode": mode,
        "retention_days": retention_days,
        "candidates_count": len(candidates),
        "deleted_count": deleted,
        "candidates": [{"path": item.path, "age_days": item.age_days} for item in candidates],
    }
    markdown = _render_markdown(payload)
    _write_reports(factory_root, payload, markdown)

    print(f"FACTORY_ROOT={factory_root}")
    print(f"JANITOR_MODE={mode}")
    print(f"RETENTION_DAYS={retention_days}")
    print(f"CANDIDATES={len(candidates)}")
    print(f"DELETED={deleted}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
