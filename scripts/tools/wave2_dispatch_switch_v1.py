#!/usr/bin/env python3
"""Wave2 dispatch switch: KillSwitch and rollback marker (SSOT-backed)."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, Tuple


class SwitchError(Exception):
    """Raised when switch operations fail."""


SSOT_PATH = Path(__file__).resolve().parents[2] / "docs" / "mswea" / "contracts" / "wave2_codex_cli_dispatch_policy_ssot_v1.md"
FENCE_RE = re.compile(r"```json\n(\{.*?\})\n```", re.DOTALL)
KILLSWITCH_RE = re.compile(r"^\s*-\s*\*\*KillSwitch:\*\*\s*(ON|OFF)\b", re.IGNORECASE | re.MULTILINE)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Wave2 dispatch switch (KillSwitch + rollback)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--status", action="store_true", help="Print current KillSwitch/rollback status")
    group.add_argument("--on", action="store_true", help="Turn KillSwitch ON")
    group.add_argument("--off", action="store_true", help="Turn KillSwitch OFF")
    group.add_argument("--rollback", action="store_true", help="Set rollback flag ON")
    return parser.parse_args()


def load_ssot() -> str:
    if not SSOT_PATH.is_file():
        raise SwitchError("missing_ssot")
    return SSOT_PATH.read_text(encoding="utf-8")


def extract_json_block(text: str) -> Dict[str, str]:
    match = FENCE_RE.search(text)
    if not match:
        return {}
    return json.loads(match.group(1))


def update_json_block(text: str, data: Dict[str, str]) -> str:
    block = json.dumps(data, indent=2, sort_keys=True)
    fence = f"```json\n{block}\n```"
    match = FENCE_RE.search(text)
    if match:
        return text[: match.start()] + fence + text[match.end() :]
    return text.rstrip() + "\n\n" + fence + "\n"


def get_killswitch_from_text(text: str) -> str:
    match = KILLSWITCH_RE.search(text)
    if not match:
        raise SwitchError("killswitch_missing")
    return match.group(1).upper()


def set_killswitch_in_text(text: str, value: str) -> str:
    if value not in {"ON", "OFF"}:
        raise SwitchError("invalid_killswitch")
    if not KILLSWITCH_RE.search(text):
        raise SwitchError("killswitch_missing")
    return KILLSWITCH_RE.sub(lambda m: m.group(0).replace(m.group(1), value), text, count=1)


def read_status(text: str) -> Tuple[str, str]:
    kill = get_killswitch_from_text(text)
    block = extract_json_block(text)
    rollback = block.get("rollback", "OFF").upper() if block else "OFF"
    return kill, rollback


def write_status(text: str, kill: str | None, rollback: str | None) -> str:
    updated = text
    if kill:
        updated = set_killswitch_in_text(updated, kill)
    block = extract_json_block(updated)
    if rollback:
        block = block or {"killswitch": get_killswitch_from_text(updated), "rollback": "OFF"}
        block["rollback"] = rollback
    if block:
        block.setdefault("killswitch", get_killswitch_from_text(updated))
        updated = update_json_block(updated, block)
    return updated


def main() -> int:
    args = parse_args()
    try:
        text = load_ssot()
        if args.status:
            kill, rollback = read_status(text)
            print(f"KILLSWITCH={kill}")
            print(f"ROLLBACK={rollback}")
            return 0

        if args.on:
            updated = write_status(text, "ON", None)
        elif args.off:
            updated = write_status(text, "OFF", None)
        elif args.rollback:
            updated = write_status(text, None, "ON")
            print("ROLLBACK_ACTIVE=true")
        else:
            raise SwitchError("no_action")

        SSOT_PATH.write_text(updated, encoding="utf-8")
        kill, rollback = read_status(updated)
        print(f"KILLSWITCH={kill}")
        print(f"ROLLBACK={rollback}")
        return 0
    except Exception as exc:
        print(f"RESULT=FAIL reason={exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
