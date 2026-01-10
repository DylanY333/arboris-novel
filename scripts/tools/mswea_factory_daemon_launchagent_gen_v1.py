#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable, Optional


def _plist_xml(label: str, program_args: list, interval_seconds: int) -> str:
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
            "  <key>StartInterval</key>",
            f"  <integer>{interval_seconds}</integer>",
            "</dict>",
            "</plist>",
        ]
    )


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory daemon launchagent generator v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--interval-seconds", type=int, default=900)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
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
    )

    print(f"FACTORY_ROOT={factory_root}")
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
