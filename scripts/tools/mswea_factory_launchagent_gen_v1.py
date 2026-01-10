#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass(frozen=True)
class LaunchAgentEntry:
    project_id: str
    kind: str
    label: str
    plist_name: str
    exec_cmd: str
    plist_content: str


def _load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _plist_xml(label: str, program_args: List[str], schedule_block: str) -> str:
    args_lines = "\n".join([f"    <string>{arg}</string>" for arg in program_args])
    return "\n".join(
        [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">',
            '<plist version="1.0">',
            "<dict>",
            "  <key>Label</key>",
            f"  <string>{label}</string>",
            "  <key>ProgramArguments</key>",
            "  <array>",
            args_lines,
            "  </array>",
            schedule_block,
            "</dict>",
            "</plist>",
        ]
    )


def _schedule_interval(interval_seconds: int) -> str:
    return "\n".join(
        [
            "  <key>StartInterval</key>",
            f"  <integer>{interval_seconds}</integer>",
        ]
    )


def _schedule_weekly(hour: int, minute: int, weekday: int) -> str:
    return "\n".join(
        [
            "  <key>StartCalendarInterval</key>",
            "  <dict>",
            "    <key>Weekday</key>",
            f"    <integer>{weekday}</integer>",
            "    <key>Hour</key>",
            f"    <integer>{hour}</integer>",
            "    <key>Minute</key>",
            f"    <integer>{minute}</integer>",
            "  </dict>",
        ]
    )


def _build_entries(factory_root: Path) -> List[LaunchAgentEntry]:
    registry_path = factory_root / "registry.json"
    data = _load_registry(registry_path)
    projects = data.get("projects", [])

    entries: List[LaunchAgentEntry] = []
    for entry in projects:
        if entry.get("status") != "active":
            continue
        project_id = str(entry.get("project_id", ""))
        repo_root = Path(str(entry.get("repo_root", "")))
        healthcheck_cmd = (
            f"python3 {repo_root}/scripts/tools/mswea_factory_healthcheck_v1.py "
            f"--factory-root {factory_root}"
        )
        health_label = f"mswea.{project_id}.healthcheck.v1"
        health_plist = f"{health_label}.plist"
        health_content = _plist_xml(
            health_label,
            ["python3", f"{repo_root}/scripts/tools/mswea_factory_healthcheck_v1.py", "--factory-root", str(factory_root)],
            _schedule_interval(900),
        )
        entries.append(
            LaunchAgentEntry(
                project_id=project_id,
                kind="healthcheck",
                label=health_label,
                plist_name=health_plist,
                exec_cmd=healthcheck_cmd,
                plist_content=health_content,
            )
        )

        weekly_script = repo_root / "scripts" / "tools" / "mswea_weekly_report_v1.py"
        if weekly_script.exists():
            weekly_cmd = f"python3 {weekly_script}"
            weekly_label = f"mswea.{project_id}.weekly_report.v1"
            weekly_plist = f"{weekly_label}.plist"
            weekly_content = _plist_xml(
                weekly_label,
                ["python3", str(weekly_script)],
                _schedule_weekly(hour=9, minute=0, weekday=0),
            )
            entries.append(
                LaunchAgentEntry(
                    project_id=project_id,
                    kind="weekly_report",
                    label=weekly_label,
                    plist_name=weekly_plist,
                    exec_cmd=weekly_cmd,
                    plist_content=weekly_content,
                )
            )

    entries.sort(key=lambda item: (item.project_id, item.kind))
    return entries


def _render_lines(factory_root: Path, entries: List[LaunchAgentEntry]) -> List[str]:
    lines = [
        f"FACTORY_ROOT={factory_root}",
        f"PROJECTS_ACTIVE={len({entry.project_id for entry in entries})}",
        f"LAUNCHAGENT_COUNT={len(entries)}",
        "PRINT_ONLY=1",
    ]
    for entry in entries:
        plist_path = f"~/Library/LaunchAgents/{entry.plist_name}"
        lines.extend(
            [
                f"PROJECT_ID={entry.project_id}",
                f"PLIST_NAME={entry.plist_name}",
                f"PLIST_PATH_SUGGESTED={plist_path}",
                f"INSTALL_CMD=launchctl load -w {plist_path}",
                f"UNINSTALL_CMD=launchctl unload -w {plist_path}",
                f"EXEC_CMD={entry.exec_cmd}",
                "PLIST_CONTENT_BEGIN",
                entry.plist_content,
                "PLIST_CONTENT_END",
            ]
        )
    return lines


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory launchagent generator v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    entries = _build_entries(factory_root)
    lines = _render_lines(factory_root, entries)
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
