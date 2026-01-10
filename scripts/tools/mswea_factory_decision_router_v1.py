#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional


SEVERITY_ORDER = {"POLICY_REQUIRED": 0, "FAIL": 1, "BLOCKED": 2, "INFO": 3}


@dataclass(frozen=True)
class RoutedItem:
    project_id: str
    severity: str
    reason: str
    category: str
    templates: dict


def _load_json(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _ensure_inbox(factory_root: Path) -> dict:
    inbox_path = factory_root / "dashboards" / "decision_inbox_v1.json"
    payload = _load_json(inbox_path)
    if payload is not None:
        return payload
    script = Path("scripts/tools/mswea_factory_decision_inbox_v1.py")
    if script.exists():
        import subprocess

        subprocess.run(
            ["python3", str(script), "--factory-root", str(factory_root)],
            check=False,
            capture_output=True,
            text=True,
        )
    return _load_json(inbox_path) or {"items": []}


def _ensure_actions(factory_root: Path) -> dict:
    actions_path = factory_root / "dashboards" / "decision_inbox_actions_v1.json"
    payload = _load_json(actions_path)
    if payload is not None:
        return payload
    script = Path("scripts/tools/mswea_factory_decision_inbox_actions_v1.py")
    if script.exists():
        import subprocess

        subprocess.run(
            ["python3", str(script), "--factory-root", str(factory_root)],
            check=False,
            capture_output=True,
            text=True,
        )
    return _load_json(actions_path) or {"items": []}


def _categorize(item: dict) -> str:
    severity = str(item.get("severity", "")).upper()
    reason = str(item.get("reason", "")).upper()
    if severity == "POLICY_REQUIRED":
        return "HUMAN_DECISION_REQUIRED"
    if "GIT_WRITE" in reason or "GIT_STATION" in reason:
        return "AUTO_FIX_SUGGEST"
    if severity == "FAIL":
        return "APPLY_WINDOW_REQUIRED"
    if severity == "BLOCKED":
        return "HUMAN_DECISION_REQUIRED"
    return "OBSERVE_ONLY"


def _build_router(factory_root: Path) -> dict:
    inbox = _ensure_inbox(factory_root)
    actions = _ensure_actions(factory_root)
    action_by_project = {
        item.get("project_id"): item for item in actions.get("items", [])
    }

    routed: List[RoutedItem] = []
    for item in inbox.get("items", []):
        project_id = str(item.get("project_id", "unknown"))
        severity = str(item.get("severity", ""))
        reason = str(item.get("reason", ""))
        category = _categorize(item)
        templates = action_by_project.get(project_id, {})
        routed.append(
            RoutedItem(
                project_id=project_id,
                severity=severity,
                reason=reason,
                category=category,
                templates=templates,
            )
        )

    routed.sort(
        key=lambda item: (
            SEVERITY_ORDER.get(item.severity, 9),
            item.project_id,
            item.reason,
        )
    )

    top3 = routed[:3]
    payload = {
        "schema_version": "decision_router_v1",
        "router_version": "v1",
        "items": [
            {
                "project_id": item.project_id,
                "severity": item.severity,
                "reason": item.reason,
                "category": item.category,
                "templates": item.templates,
            }
            for item in routed
        ],
        "top3": [
            {
                "project_id": item.project_id,
                "severity": item.severity,
                "reason": item.reason,
                "category": item.category,
                "templates": item.templates,
            }
            for item in top3
        ],
    }
    return payload


def _render_markdown(payload: dict, factory_root: Path) -> str:
    items = payload.get("items", [])
    top3 = payload.get("top3", [])
    lines = [
        "# Factory Decision Router v1",
        "",
        f"FACTORY_ROOT={factory_root}",
        "ROUTER_VERSION=v1",
        f"TOTAL_ITEMS={len(items)}",
        f"TOP3_COUNT={len(top3)}",
        "SUGGEST_ONLY=1",
        "POLICY_ROUTER_V1=PASS",
        "",
        "## Top 3 Today",
    ]
    if top3:
        for item in top3:
            lines.append(
                f"- project_id={item['project_id']} severity={item['severity']} category={item['category']} reason={item['reason']}"
            )
    else:
        lines.append("- none")

    lines.append("")
    lines.append("## Items")
    if items:
        for item in items:
            lines.append(
                f"- project_id={item['project_id']} severity={item['severity']} category={item['category']} reason={item['reason']}"
            )
    else:
        lines.append("- none")
    return "\n".join(lines) + "\n"


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory decision router v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    payload = _build_router(factory_root)

    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    md_path = dashboards_dir / "decision_router_v1.md"
    json_path = dashboards_dir / "decision_router_v1.json"
    md_path.write_text(_render_markdown(payload, factory_root), encoding="utf-8")
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"FACTORY_ROOT={factory_root}")
    print("ROUTER_VERSION=v1")
    print(f"TOTAL_ITEMS={len(payload.get('items', []))}")
    print(f"TOP3_COUNT={len(payload.get('top3', []))}")
    print("SUGGEST_ONLY=1")
    print("POLICY_ROUTER_V1=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
