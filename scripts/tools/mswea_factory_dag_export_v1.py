#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, List, Optional, Tuple


def _read_json(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _find_latest(factory_root: Path, pattern: str) -> Optional[Path]:
    candidates = sorted(factory_root.rglob(pattern))
    return candidates[-1] if candidates else None


def _load_tasks(snapshot_path: Optional[Path]) -> List[dict]:
    if not snapshot_path:
        return []
    payload = _read_json(snapshot_path) or {}
    tasks = payload.get("tasks", [])
    return tasks if isinstance(tasks, list) else []


def _extract_edges(tasks: List[dict]) -> List[Tuple[str, str]]:
    edges: List[Tuple[str, str]] = []
    for task in tasks:
        if not isinstance(task, dict):
            continue
        task_id = str(task.get("task_id", "")).strip()
        deps = task.get("depends_on") or []
        if not isinstance(deps, list):
            deps = []
        for dep in deps:
            dep_id = str(dep).strip()
            if task_id and dep_id:
                edges.append((dep_id, task_id))
    edges.sort()
    return edges


def _render_mermaid(edges: List[Tuple[str, str]]) -> str:
    lines = ["graph TD"]
    for dep, task in edges:
        lines.append(f"  {dep} --> {task}")
    return "\n".join(lines) + "\n"


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory DAG export v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--snapshot-path")
    parser.add_argument("--ledger-path")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    snapshot_path = Path(args.snapshot_path).expanduser().resolve() if args.snapshot_path else None
    if not snapshot_path:
        snapshot_path = _find_latest(factory_root, "roadmap_snapshot_v*.json")
        if not snapshot_path:
            snapshot_path = _find_latest(factory_root, "snapshot_v*.json")

    _ = Path(args.ledger_path).expanduser().resolve() if args.ledger_path else _find_latest(factory_root, "task_ledger_v*.json")

    tasks = _load_tasks(snapshot_path)
    edges = _extract_edges(tasks)
    mermaid = _render_mermaid(edges)

    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    output_path = dashboards_dir / "factory_dag_graph_v1.md"
    output_path.write_text(mermaid, encoding="utf-8")

    print("DAG_EXPORT_VERSION=v1")
    print(f"DAG_GRAPH_PATH={output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
