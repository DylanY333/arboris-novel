#!/usr/bin/env python3
import argparse
import re
import sys
from pathlib import Path


def _sanitize_task_id(task_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "_", task_id)


def _render_template(task_id: str) -> str:
    policy_id = _sanitize_task_id(task_id)
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        f"TASK_ID={task_id}",
        "",
        "# Scope check placeholder",
        "# TODO: add scope validation",
        "",
        "# Test/guard execution placeholder",
        "# TODO: add guard command",
        "",
        f"echo POLICY_{policy_id}=PASS",
        "echo exit=0",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate MSWEA guard template v1.")
    parser.add_argument("--task-id", required=True, help="Task ID for guard")
    parser.add_argument("--out", required=True, help="Output guard path")
    parser.add_argument("--force", action="store_true", help="Overwrite existing file")
    args = parser.parse_args()

    out_path = Path(args.out)
    if out_path.exists() and not args.force:
        print("REFUSE_OVERWRITE=1")
        return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(_render_template(args.task_id), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
