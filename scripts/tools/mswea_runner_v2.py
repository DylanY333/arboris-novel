#!/usr/bin/env python3
import argparse
import os
import sys

REPO_ROOT = os.path.abspath(os.getcwd())
sys.path.insert(0, REPO_ROOT)

from tools.mswea.mswea_core.runner.runner_executor_v2 import run_guard


def parse_args():
    parser = argparse.ArgumentParser(description="MSWEA runner v2")
    parser.add_argument("--task-id", dest="task_id")
    parser.add_argument("--guard-path", dest="guard_path")
    return parser.parse_args()


def main():
    args = parse_args()
    repo_root = REPO_ROOT
    try:
        result = run_guard(args.task_id, args.guard_path, repo_root)
    except ValueError as exc:
        print(f"RUNNER_EXECUTOR=FAIL")
        print(f"TASK_ID={args.task_id or ''}")
        print(f"GUARD_PATH={args.guard_path or ''}")
        print("ARTIFACT_DIR=")
        print("exit=2")
        print(str(exc), file=sys.stderr)
        return 2

    if result["state"] == "BLOCKED":
        print("RUNNER_PREFLIGHT=BLOCKED")
        for blocker in result.get("blockers", []):
            print(f"{blocker}=1")
    print(f"RUNNER_EXECUTOR={result['state']}")
    print(f"TASK_ID={result['task_id']}")
    print(f"GUARD_PATH={result['guard_path']}")
    print(f"ARTIFACT_DIR={result['artifact_dir']}")
    print(f"exit={result['exit_code']}")
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
