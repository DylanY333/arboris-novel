#!/usr/bin/env python3
import json
import sys


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}

    failure_class = str(data.get("failure_class") or "").strip()
    confidence = str(data.get("confidence") or "").strip()

    policy_id = "w3_codex_failure_policy_v1"
    decision = "ABORT"
    human_required = "true"
    retry = "false"
    reason = "failure_class_unknown_low_confidence"

    if failure_class != "unknown" or confidence != "low":
        decision = "ABORT"
        human_required = "true"
        retry = "false"
        reason = "failure_class_unknown_low_confidence"

    print(f"POLICY_ID={policy_id}")
    print(f"DECISION={decision}")
    print(f"HUMAN_REQUIRED={human_required}")
    print(f"RETRY={retry}")
    print(f"REASON={reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
