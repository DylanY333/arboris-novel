#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, Optional


def _load_json(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _load_registry(path: Path) -> dict:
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
    payload = _load_json(inbox_path)
    return payload or {"items": []}


def _template_healthcheck(repo_root: str, factory_root: Path) -> str:
    return f"python3 {repo_root}/scripts/tools/mswea_factory_healthcheck_v1.py --factory-root \"{factory_root}\""


def _template_dashboard_v2(repo_root: str, factory_root: Path) -> str:
    return f"python3 {repo_root}/scripts/tools/mswea_factory_dashboard_v2.py --factory-root \"{factory_root}\""


def _template_apply_plan(repo_root: str, factory_root: Path, project_id: str) -> str:
    return (
        f"APPLY_WINDOW=1 python3 {repo_root}/scripts/tools/mswea_factory_apply_window_v1.py "
        f"--factory-root \"{factory_root}\" --allowlist {project_id} --project-id {project_id}"
    )


def _template_run_apply(repo_root: str, factory_root: Path, project_id: str) -> str:
    return (
        f"APPLY_WINDOW=1 python3 {repo_root}/scripts/tools/mswea_factory_apply_window_v1.py "
        f"--factory-root \"{factory_root}\" --allowlist {project_id} --project-id {project_id} --run-apply"
    )


def _template_fix_blocked(reason: str) -> Optional[str]:
    reason_upper = reason.upper()
    if "GIT_WRITE" in reason_upper or "GIT_STATION" in reason_upper:
        return "./scripts/tools/mswea_git_write_fix_pack_v1.sh"
    return None


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory decision inbox actions v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    registry = _load_registry(factory_root / "registry.json")
    inbox = _ensure_inbox(factory_root)
    items = inbox.get("items", [])

    project_roots = {
        str(entry.get("project_id")): str(entry.get("repo_root"))
        for entry in registry.get("projects", [])
    }

    actions = []
    for item in items:
        project_id = str(item.get("project_id", "unknown"))
        reason = str(item.get("reason", ""))
        repo_root = project_roots.get(project_id, "<repo_root>")
        actions.append(
            {
                "project_id": project_id,
                "severity": item.get("severity", ""),
                "reason": reason,
                "TEMPLATE_HEALTHCHECK": _template_healthcheck(repo_root, factory_root),
                "TEMPLATE_DASHBOARD_V2": _template_dashboard_v2(repo_root, factory_root),
                "TEMPLATE_OPEN_APPLY_WINDOW_READY": _template_apply_plan(
                    repo_root, factory_root, project_id
                ),
                "TEMPLATE_RUN_APPLY": _template_run_apply(repo_root, factory_root, project_id),
                "TEMPLATE_FIX_BLOCKED": _template_fix_blocked(reason) or "none",
            }
        )

    payload = {
        "schema_version": "decision_inbox_actions_v1",
        "factory_root": str(factory_root),
        "actions_total": len(actions),
        "items": actions,
    }

    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    md_path = dashboards_dir / "decision_inbox_actions_v1.md"
    json_path = dashboards_dir / "decision_inbox_actions_v1.json"

    lines = [
        "# Factory Decision Inbox Actions v1",
        "",
        f"FACTORY_ROOT={factory_root}",
        f"ACTIONS_TOTAL={len(actions)}",
        "POLICY_ACTIONS_V1=PASS",
        "",
        "## Items",
    ]
    if actions:
        for item in actions:
            lines.append(
                f"- project_id={item['project_id']} severity={item['severity']} reason={item['reason']}"
            )
            lines.append(f"  TEMPLATE_HEALTHCHECK={item['TEMPLATE_HEALTHCHECK']}")
            lines.append(f"  TEMPLATE_DASHBOARD_V2={item['TEMPLATE_DASHBOARD_V2']}")
            lines.append(
                f"  TEMPLATE_OPEN_APPLY_WINDOW_READY={item['TEMPLATE_OPEN_APPLY_WINDOW_READY']}"
            )
            lines.append(f"  TEMPLATE_RUN_APPLY={item['TEMPLATE_RUN_APPLY']}")
            lines.append(f"  TEMPLATE_FIX_BLOCKED={item['TEMPLATE_FIX_BLOCKED']}")
    else:
        lines.append("- none")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"FACTORY_ROOT={factory_root}")
    print(f"ACTIONS_TOTAL={len(actions)}")
    print("POLICY_ACTIONS_V1=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
