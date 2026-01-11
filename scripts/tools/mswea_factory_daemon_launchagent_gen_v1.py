#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Iterable, Optional


def _plist_xml(label: str, program_args: list, interval_seconds: int, env_vars: dict) -> str:
    args_lines = "\n".join([f"    <string>{arg}</string>" for arg in program_args])
    env_lines = []
    if env_vars:
        env_lines.append("  <key>EnvironmentVariables</key>")
        env_lines.append("  <dict>")
        for key, value in env_vars.items():
            env_lines.append(f"    <key>{key}</key>")
            env_lines.append(f"    <string>{value}</string>")
        env_lines.append("  </dict>")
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
            *env_lines,
            "  <key>StartInterval</key>",
            f"  <integer>{interval_seconds}</integer>",
            "</dict>",
            "</plist>",
        ]
    )


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory daemon launchagent generator v1")
    parser.add_argument("--factory-root")
    parser.add_argument("--interval-seconds", type=int, default=900)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root_value = args.factory_root or os.environ.get("FACTORY_ROOT")
    if not factory_root_value:
        print("ERROR: FACTORY_ROOT is required")
        return 1
    factory_root = Path(factory_root_value).expanduser().resolve()
    git_station_root = os.environ.get("GIT_STATION_ROOT")
    repo_root = Path.cwd().resolve()
    plist_name = "mswea.factory.daemon.v1.plist"
    plist_path = f"~/Library/LaunchAgents/{plist_name}"
    exec_cmd = (
        f"python3 {repo_root}/scripts/tools/mswea_factory_daemon_v1.py "
        f"--factory-root {factory_root} --loop --interval-seconds {args.interval_seconds}"
    )
    content = _plist_xml(
        "mswea.factory.daemon.v1",
        [
            "python3",
            f"{repo_root}/scripts/tools/mswea_factory_daemon_v1.py",
            "--factory-root",
            str(factory_root),
            "--loop",
            "--interval-seconds",
            str(args.interval_seconds),
        ],
        args.interval_seconds,
        {"FACTORY_ROOT": str(factory_root), **({"GIT_STATION_ROOT": git_station_root} if git_station_root else {})},
    )

    print(f"FACTORY_ROOT={factory_root}")
    if git_station_root:
        print(f"GIT_STATION_ROOT={git_station_root}")
    print("PRINT_ONLY=1")
    print(f"PLIST_NAME={plist_name}")
    print(f"INSTALL_CMD=launchctl load -w {plist_path}")
    print(f"UNINSTALL_CMD=launchctl unload -w {plist_path}")
    print(f"EXEC_CMD={exec_cmd}")
    print("PLIST_CONTENT_BEGIN")
    print(content)
    print("PLIST_CONTENT_END")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
