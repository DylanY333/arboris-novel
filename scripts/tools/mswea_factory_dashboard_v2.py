#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_factory_status(path: Path) -> Dict[str, Tuple[str, str]]:
    if not path.exists():
        return {}
    lines = path.read_text(encoding="utf-8").splitlines()
    rows: Dict[str, Tuple[str, str]] = {}
    for line in lines:
        if not line.strip() or line.startswith("#") or line.startswith("Project"):
            continue
        parts = line.split()
        if len(parts) < 3:
            continue
        project_id, status, reason = parts[0], parts[1], parts[2]
        rows[project_id] = (status, reason)
    return rows


def _read_json(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _read_audit_tail(path: Path, limit: int = 5) -> List[dict]:
    if not path.exists():
        return []
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    tail = lines[-limit:]
    payloads: List[dict] = []
    for line in tail:
        try:
            payloads.append(json.loads(line))
        except json.JSONDecodeError:
            payloads.append({"raw": line})
    return payloads


def _read_roadmap(path: Path) -> List[dict]:
    if not path.exists():
        return []
    payload = json.loads(path.read_text(encoding="utf-8"))
    tasks = payload.get("tasks", [])
    return tasks if isinstance(tasks, list) else []


def _evaluate_readiness(tasks: List[dict], status_map: Dict[str, str]) -> Dict[str, List[str]]:
    locked_tasks: Dict[str, List[str]] = {}
    for task in tasks:
        if not isinstance(task, dict):
            continue
        task_id = str(task.get("task_id", ""))
        deps = task.get("depends_on") or []
        if not isinstance(deps, list):
            deps = []
        missing: List[str] = []
        for dep in deps:
            dep_id = str(dep)
            if status_map.get(dep_id) != "DONE":
                missing.append(dep_id)
        if missing:
            locked_tasks[task_id] = sorted(missing)
    return locked_tasks


def _collect_project_data(factory_root: Path, entry: dict, status_rows: Dict[str, Tuple[str, str]]) -> dict:
    project_id = str(entry.get("project_id", "unknown"))
    artifacts_root = Path(str(entry.get("artifacts_root", "")))
    repo_root = Path(str(entry.get("repo_root", "")))

    snapshot_path = artifacts_root / "mswea" / "roadmap" / "snapshot_v1.json"
    weekly_report_path = artifacts_root / "mswea" / "weekly" / "weekly_report_v1.md"
    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    roadmap_path = repo_root / "docs" / "mswea" / "roadmap" / "roadmap_v1.json"

    snapshot = _read_json(snapshot_path) or {}
    ready_tasks = snapshot.get("ready_tasks") if isinstance(snapshot.get("ready_tasks"), list) else []
    ready_top5 = [str(task_id) for task_id in ready_tasks[:5]]

    tasks = snapshot.get("tasks") if isinstance(snapshot.get("tasks"), list) else []
    status_map = {}
    blocked_map: Dict[str, List[str]] = {}
    for task in tasks:
        if not isinstance(task, dict):
            continue
        task_id = str(task.get("task_id", ""))
        status_map[task_id] = str(task.get("status", ""))
        if status_map[task_id] == "BLOCKED":
            blocked_map[task_id] = []

    locked_tasks = _evaluate_readiness(_read_roadmap(roadmap_path), status_map)
    for task_id, missing in locked_tasks.items():
        blocked_map.setdefault(task_id, missing)

    blocked_entries = [
        {"task_id": task_id, "missing_deps": missing}
        for task_id, missing in sorted(blocked_map.items())
    ]

    status, reason = status_rows.get(project_id, ("UNKNOWN", "NO_HEALTHCHECK"))

    return {
        "project_id": project_id,
        "status": status,
        "reason": reason,
        "next_ready_top5": ready_top5,
        "blocked": blocked_entries,
        "weekly_report_path": str(weekly_report_path) if weekly_report_path.exists() else None,
        "local_exec_audit_tail": _read_audit_tail(audit_path),
    }


def _render_markdown(generated_at: str, summary_rows: List[dict], projects: List[dict]) -> str:
    lines = [
        "# Factory Dashboard v2",
        "",
        f"Generated at: {generated_at}",
        "",
        "project_id | status | reason | next_ready_top5_count | blocked_count",
        "--- | --- | --- | --- | ---",
    ]
    for row in summary_rows:
        lines.append(
            f"{row['project_id']} | {row['status']} | {row['reason']} | "
            f"{row['next_ready_top5_count']} | {row['blocked_count']}"
        )

    for project in projects:
        lines.extend(
            [
                "",
                f"## Project: {project['project_id']}",
                f"Status: {project['status']} ({project['reason']})",
                "",
                "### Next READY Top 5",
            ]
        )
        if project["next_ready_top5"]:
            for task_id in project["next_ready_top5"]:
                lines.append(f"- {task_id}")
        else:
            lines.append("- none")

        lines.append("")
        lines.append("### BLOCKED")
        if project["blocked"]:
            for blocked in project["blocked"]:
                missing = ",".join(blocked.get("missing_deps") or [])
                lines.append(f"- {blocked['task_id']} missing=[{missing}]")
        else:
            lines.append("- none")

        lines.append("")
        lines.append("### Latest weekly report")
        lines.append(project["weekly_report_path"] or "none")

        lines.append("")
        lines.append("### Local exec audit tail")
        tail = project["local_exec_audit_tail"]
        if tail:
            for entry in tail:
                event_type = entry.get("event_type", "")
                result = entry.get("result", "")
                task_id = entry.get("task_id", "")
                lines.append(f"- {event_type} {result} {task_id}".strip())
        else:
            lines.append("- none")

    return "\n".join(lines) + "\n"


def _build_dashboard(factory_root: Path) -> Tuple[dict, str]:
    registry_path = factory_root / "registry.json"
    dashboard_dir = factory_root / "dashboards"
    dashboard_dir.mkdir(parents=True, exist_ok=True)

    data = _load_registry(registry_path)
    projects = data.get("projects", [])
    status_rows = _parse_factory_status(dashboard_dir / "factory_status_v1.md")
    generated_at = _now_iso()

    project_payloads = [
        _collect_project_data(factory_root, entry, status_rows) for entry in projects
    ]
    project_payloads.sort(key=lambda item: item["project_id"])

    summary_rows = [
        {
            "project_id": project["project_id"],
            "status": project["status"],
            "reason": project["reason"],
            "next_ready_top5_count": len(project["next_ready_top5"]),
            "blocked_count": len(project["blocked"]),
        }
        for project in project_payloads
    ]

    payload = {
        "schema_version": "factory_dashboard_v2",
        "generated_at": generated_at,
        "summary": summary_rows,
        "projects": project_payloads,
    }

    markdown = _render_markdown(generated_at, summary_rows, project_payloads)
    return payload, markdown


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory dashboard v2")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    payload, markdown = _build_dashboard(factory_root)

    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    md_path = dashboards_dir / "factory_dashboard_v2.md"
    json_path = dashboards_dir / "factory_dashboard_v2.json"

    md_path.write_text(markdown, encoding="utf-8")
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
