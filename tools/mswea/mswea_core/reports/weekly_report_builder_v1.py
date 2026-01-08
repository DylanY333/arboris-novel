from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


@dataclass(frozen=True)
class WeeklyReportPaths:
    artifacts_root: Path

    @property
    def roadmap_snapshot(self) -> Path:
        return self.artifacts_root / "mswea" / "roadmap" / "snapshot_v1.json"

    @property
    def ledger(self) -> Path:
        return self.artifacts_root / "mswea" / "roadmap" / "ledger_v1.jsonl"

    @property
    def failure_patterns(self) -> Path:
        return self.artifacts_root / "mswea" / "evolution" / "failure_patterns_v1.json"

    @property
    def drift_report(self) -> Path:
        return self.artifacts_root / "mswea" / "evolution" / "drift_report_v1.json"

    @property
    def proposals_index(self) -> Path:
        return (
            self.artifacts_root
            / "mswea"
            / "evolution"
            / "proposals"
            / "proposals_index_v1.json"
        )

    @property
    def approvals_audit(self) -> Path:
        return (
            self.artifacts_root
            / "mswea"
            / "evolution"
            / "approvals"
            / "audit_log_v1.json"
        )

    @property
    def reports_root(self) -> Path:
        return self.artifacts_root / "mswea" / "reports"

    @property
    def report_json(self) -> Path:
        return self.reports_root / "weekly_report_v1.json"

    @property
    def report_md(self) -> Path:
        return self.reports_root / "weekly_report_v1.md"


EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.is_file():
        return []
    events: List[Dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        events.append(json.loads(line))
    return events


def _parse_iso(ts: str) -> Optional[datetime]:
    value = ts.strip()
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def _latest_timestamp(paths: Iterable[Path], events: Iterable[Dict[str, Any]]) -> datetime:
    latest = EPOCH
    for event in events:
        ts = event.get("ts_utc")
        if isinstance(ts, str):
            parsed = _parse_iso(ts)
            if parsed and parsed > latest:
                latest = parsed
    for path in paths:
        if path.exists():
            mtime = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
            if mtime > latest:
                latest = mtime
    return latest


def _format_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _normalize_failure_patterns(payload: Any) -> List[str]:
    if isinstance(payload, dict):
        payload = payload.get("patterns", payload.get("items", payload.get("failures", [])))
    if isinstance(payload, list):
        normalized: List[tuple[int, str]] = []
        for item in payload:
            if isinstance(item, dict):
                label = str(item.get("pattern") or item.get("name") or item.get("id") or item)
                count = item.get("count")
                if not isinstance(count, int):
                    count = 0
                normalized.append((count, label))
            else:
                normalized.append((0, str(item)))
        normalized.sort(key=lambda item: (-item[0], item[1]))
        return [label for _, label in normalized[:5]]
    return []


def _normalize_drift(payload: Any) -> List[str]:
    if isinstance(payload, dict):
        items = payload.get("issues") or payload.get("drift") or payload.get("items")
    else:
        items = payload
    if isinstance(items, list):
        normalized: List[str] = []
        for item in items:
            if isinstance(item, dict):
                detail = item.get("message") or item.get("detail") or item.get("type") or item
                normalized.append(str(detail))
            else:
                normalized.append(str(item))
        return sorted(normalized)[:5]
    return []


def _normalize_proposals(payload: Any) -> Dict[str, int]:
    proposals: Iterable[Any] = []
    if isinstance(payload, dict):
        proposals = payload.get("proposals", payload.get("items", []))
    if not isinstance(proposals, list):
        return {}
    counts: Dict[str, int] = {}
    for proposal in proposals:
        status = None
        if isinstance(proposal, dict):
            status = proposal.get("status")
        if not status:
            status = "UNKNOWN"
        counts[str(status)] = counts.get(str(status), 0) + 1
    return dict(sorted(counts.items()))


def _normalize_approvals(payload: Any) -> int:
    if isinstance(payload, dict):
        entries = payload.get("entries") or payload.get("events") or payload.get("items")
        if isinstance(entries, list):
            return len(entries)
    if isinstance(payload, list):
        return len(payload)
    return 0


def build_weekly_report(
    base_dir: str | Path | None = None,
    artifacts_root: str | Path | None = None,
) -> Dict[str, Any]:
    if artifacts_root:
        artifacts_path = Path(artifacts_root)
    else:
        root = Path(base_dir) if base_dir else Path.cwd()
        artifacts_path = root / "artifacts"

    paths = WeeklyReportPaths(artifacts_root=artifacts_path)
    paths.reports_root.mkdir(parents=True, exist_ok=True)

    ledger_events = _read_jsonl(paths.ledger)
    snapshot = _read_json(paths.roadmap_snapshot) if paths.roadmap_snapshot.is_file() else None

    evolution_failure = _read_json(paths.failure_patterns) if paths.failure_patterns.is_file() else None
    evolution_drift = _read_json(paths.drift_report) if paths.drift_report.is_file() else None
    evolution_proposals = _read_json(paths.proposals_index) if paths.proposals_index.is_file() else None
    evolution_approvals = _read_json(paths.approvals_audit) if paths.approvals_audit.is_file() else None

    time_inputs = [
        paths.roadmap_snapshot,
        paths.ledger,
        paths.failure_patterns,
        paths.drift_report,
        paths.proposals_index,
        paths.approvals_audit,
    ]
    window_end = _latest_timestamp(time_inputs, ledger_events)
    window_start = window_end - timedelta(days=7)

    roadmap_status = "OK" if snapshot else "MISSING"
    ledger_status = "OK" if ledger_events else "MISSING"

    modules: List[Dict[str, Any]] = []
    blocked_tasks: List[Dict[str, str]] = []
    if snapshot:
        for module in snapshot.get("modules", []):
            progress = module.get("progress", {})
            modules.append(
                {
                    "module_id": module.get("module_id", ""),
                    "done": progress.get("done", 0),
                    "total": progress.get("total", 0),
                }
            )
        modules.sort(key=lambda item: item.get("module_id", ""))
        for task in snapshot.get("tasks", []):
            if task.get("status") == "BLOCKED":
                blocked_tasks.append(
                    {
                        "task_id": task.get("task_id", ""),
                        "title": task.get("title", ""),
                    }
                )
        blocked_tasks.sort(key=lambda item: item.get("task_id", ""))

    last_events: List[Dict[str, Any]] = []
    if ledger_events:
        for event in ledger_events[-10:]:
            last_events.append(
                {
                    "event_type": event.get("event_type", ""),
                    "result": event.get("result", ""),
                    "task_id": event.get("task_id", ""),
                    "ts_utc": event.get("ts_utc", ""),
                }
            )

    failure_patterns = _normalize_failure_patterns(evolution_failure) if evolution_failure else []
    drift_highlights = _normalize_drift(evolution_drift) if evolution_drift else []
    proposal_status = _normalize_proposals(evolution_proposals) if evolution_proposals else {}
    approvals_count = _normalize_approvals(evolution_approvals) if evolution_approvals else 0

    actions: List[str] = []
    for task in blocked_tasks:
        if len(actions) >= 3:
            break
        actions.append(f"Resolve blocked task: {task.get('task_id', '')}")
    if len(actions) < 3:
        for pattern in failure_patterns:
            if len(actions) >= 3:
                break
            actions.append(f"Investigate failure pattern: {pattern}")
    if len(actions) < 3:
        for drift in drift_highlights:
            if len(actions) >= 3:
                break
            actions.append(f"Fix drift: {drift}")

    report = {
        "schema_version": "weekly_report_v1",
        "window": {
            "start": _format_iso(window_start),
            "end": _format_iso(window_end),
        },
        "roadmap": {
            "status": roadmap_status,
            "modules": modules,
            "blocked_tasks": blocked_tasks,
        },
        "ledger": {
            "status": ledger_status,
            "events": last_events,
        },
        "evolution": {
            "failure_patterns": {
                "status": "OK" if evolution_failure else "MISSING",
                "top": failure_patterns,
            },
            "drift": {
                "status": "OK" if evolution_drift else "MISSING",
                "highlights": drift_highlights,
            },
            "proposals": {
                "status": "OK" if evolution_proposals else "MISSING",
                "by_status": proposal_status,
            },
            "approvals": {
                "status": "OK" if evolution_approvals else "MISSING",
                "count": approvals_count,
            },
        },
        "next_best_actions": actions,
    }

    paths.report_json.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# Weekly Report v1",
        "",
        f"Window: {report['window']['start']} -> {report['window']['end']}",
        "",
        "## Roadmap Progress",
    ]
    if roadmap_status == "MISSING":
        lines.append("MISSING")
    else:
        lines.extend(["module_id | done | total", "--- | --- | ---"])
        for module in modules:
            lines.append(f"{module['module_id']} | {module['done']} | {module['total']}")

    lines.extend(["", "## Blocked Tasks"])
    if not blocked_tasks:
        lines.append("- none")
    else:
        for task in blocked_tasks:
            lines.append(f"- {task['task_id']}: {task['title']}")

    lines.extend(["", "## Ledger (last 10)"])
    if ledger_status == "MISSING":
        lines.append("MISSING")
    else:
        for event in last_events:
            lines.append(
                f"- {event['event_type']} {event['result']} {event['task_id']} {event['ts_utc']}"
            )

    lines.extend(["", "## Failure Patterns"])
    if evolution_failure is None:
        lines.append("MISSING")
    elif not failure_patterns:
        lines.append("- none")
    else:
        for pattern in failure_patterns:
            lines.append(f"- {pattern}")

    lines.extend(["", "## Drift Highlights"])
    if evolution_drift is None:
        lines.append("MISSING")
    elif not drift_highlights:
        lines.append("- none")
    else:
        for drift in drift_highlights:
            lines.append(f"- {drift}")

    lines.extend(["", "## Proposal Status"])
    if evolution_proposals is None:
        lines.append("MISSING")
    elif not proposal_status:
        lines.append("- none")
    else:
        for status, count in proposal_status.items():
            lines.append(f"- {status}: {count}")

    lines.extend(["", "## Next Best Actions"])
    if not actions:
        lines.append("- none")
    else:
        for action in actions:
            lines.append(f"- {action}")

    paths.report_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return report
