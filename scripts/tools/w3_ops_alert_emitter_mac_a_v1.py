#!/usr/bin/env python3
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def now_ts():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def last_value(pattern, lines):
    for line in reversed(lines):
        m = re.search(pattern, line)
        if m:
            return m.group(1)
    return ""


def last_int(pattern, lines):
    val = last_value(pattern, lines)
    if not val:
        return 0
    try:
        return int(val)
    except ValueError:
        return 0


def main():
    text = sys.stdin.read()
    lines = text.splitlines()

    ts = now_ts()
    base_dir = Path("artifacts") / "w3_alerts" / "mac_a" / ts
    base_dir.mkdir(parents=True, exist_ok=True)

    raw_tail_path = base_dir / "raw_tail.txt"
    tail_lines = lines[-200:]
    raw_tail_path.write_text("\n".join(tail_lines) + ("\n" if tail_lines else ""), encoding="utf-8")

    round_start = last_value(r"^ROUND_START=(.+)$", lines)
    round_end = last_value(r"^ROUND_END=(.+)$", lines)
    mode = last_value(r"^MODE=(.+)$", lines)

    puller_result = last_value(r"^PULLER_RESULT=([^\s]+)", lines)
    generator_result = last_value(r"^GENERATOR_RESULT=([^\s]+)", lines)
    l3_result = last_value(r"^L3_RESULT=([^\s]+)", lines)
    l4_result = last_value(r"^L4_RESULT=([^\s]+)", lines)
    drive_sender_result = last_value(r"^DRIVE_SENDER_RESULT=([^\s]+)", lines)

    pull_tasks_found = last_int(r"^PULL_TASKS_FOUND=([0-9]+)$", lines)
    l2b_created = last_int(r"^L2B_CREATED=([0-9]+)$", lines)
    l3_commits = last_int(r"^L3_COMMITS=([0-9]+)$", lines)
    l4_writebacks_ok = last_int(r"^L4_WRITEBACKS_OK=([0-9]+)$", lines)

    drive_delivery_ok_raw = last_value(r"^DRIVE_DELIVERY_OK=([^\s]+)$", lines).lower()
    drive_delivery_ok = True if drive_delivery_ok_raw == "true" else False if drive_delivery_ok_raw == "false" else None

    reasons = []

    for label, value in (
        ("PULLER_RESULT", puller_result),
        ("GENERATOR_RESULT", generator_result),
        ("L3_RESULT", l3_result),
        ("L4_RESULT", l4_result),
    ):
        if value == "FAIL":
            reasons.append(f"{label}=FAIL")

    if drive_delivery_ok is False:
        reasons.append("DRIVE_DELIVERY_OK=false")

    if any("RESULT=FAIL" in line for line in lines):
        for line in lines:
            if "RESULT=FAIL" in line:
                reasons.append(line.strip())
                break

    ssh_error_patterns = [
        r"ssh: .*Operation not permitted",
        r"ssh: .*Permission denied",
        r"scp: .*Connection closed",
    ]
    for line in lines:
        for pat in ssh_error_patterns:
            if re.search(pat, line):
                reasons.append("ssh_permission_error")
                break

    overall = "OK"
    if reasons:
        overall = "DEGRADED"

    alert = {
        "ts_utc": ts,
        "round_start": round_start,
        "round_end": round_end,
        "mode": mode,
        "overall": overall,
        "signals": {
            "puller_result": puller_result,
            "pull_tasks_found": pull_tasks_found,
            "generator_result": generator_result,
            "l2b_created": l2b_created,
            "l3_result": l3_result,
            "l3_commits": l3_commits,
            "l4_result": l4_result,
            "l4_writebacks_ok": l4_writebacks_ok,
            "drive_sender_result": drive_sender_result,
            "drive_delivery_ok": drive_delivery_ok if drive_delivery_ok is not None else False,
        },
        "reasons": reasons,
        "raw_tail_path": str(raw_tail_path),
    }

    (base_dir / "alert.json").write_text(json.dumps(alert, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
