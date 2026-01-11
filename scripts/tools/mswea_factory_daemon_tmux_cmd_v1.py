#!/usr/bin/env python3
from __future__ import annotations

import os
from pathlib import Path


def main() -> int:
    factory_root = os.environ.get("FACTORY_ROOT")
    if not factory_root:
        print("ERROR: FACTORY_ROOT is required")
        return 1
    interval = os.environ.get("DAEMON_INTERVAL_SECONDS", "900")
    repo_root = Path.cwd().resolve()
    session = "mswea-factory-daemon"

    cmd = (
        f"python3 {repo_root}/scripts/tools/mswea_factory_daemon_v1.py "
        f"--factory-root {factory_root} --loop --interval-seconds {interval}"
    )

    print(f"FACTORY_ROOT={factory_root}")
    print(f"INTERVAL_SECONDS={interval}")
    print(f"TMUX_SESSION={session}")
    print(f"TMUX_START_CMD=tmux new-session -d -s {session} \"{cmd}\"")
    print(f"TMUX_ATTACH_CMD=tmux attach -t {session}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
