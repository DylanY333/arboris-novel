#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


SIGNALS = [
    ("network_dns", "high", ["Could not resolve host", "Name or service not known"]),
    ("network_timeout", "high", ["timeout", "stream disconnected"]),
    ("permission_denied", "high", ["Operation not permitted", "permission denied"]),
    ("session_fs", "high", [".codex/sessions", "cannot access session files"]),
    ("prompt_invalid", "medium", ["invalid prompt", "empty input"]),
    ("cli_invocation", "high", ["unknown flag", "unexpected argument"]),
]


def load_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return ""


def extract_task_id(l2b_dir: Path) -> str:
    # artifacts/w3_l2b/<TASK_ID>/<TS>
    return l2b_dir.parent.name


def extract_exit(text: str) -> int:
    for line in text.splitlines():
        if line.startswith("CODEX_EXIT="):
            try:
                return int(line.split("=", 1)[1].strip())
            except ValueError:
                break
    return -1


def classify(text: str) -> tuple[str, str, str]:
    lower = text
    for cls, confidence, needles in SIGNALS:
        for needle in needles:
            if needle in lower:
                return cls, confidence, needle
    return "unknown", "low", ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--l2b", required=True, help="Path to L2B directory")
    args = parser.parse_args()

    l2b_dir = Path(args.l2b)
    last_message = l2b_dir / "codex.last_message.txt"
    stderr = l2b_dir / "codex.stderr.txt"

    text = load_text(last_message)
    source = "codex.last_message.txt"
    if not text:
        text = load_text(stderr)
        source = "codex.stderr.txt"
    if not text:
        print(json.dumps({
            "task_id": extract_task_id(l2b_dir),
            "l2b_dir": str(l2b_dir),
            "codex_exit": -1,
            "failure_class": "unknown",
            "confidence": "low",
            "matched_signal": "",
            "source": source,
        }, indent=2, sort_keys=True))
        return 1

    failure_class, confidence, matched = classify(text)
    payload = {
        "task_id": extract_task_id(l2b_dir),
        "l2b_dir": str(l2b_dir),
        "codex_exit": extract_exit(text),
        "failure_class": failure_class,
        "confidence": confidence,
        "matched_signal": matched,
        "source": source,
    }
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
