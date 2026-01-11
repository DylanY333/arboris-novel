#!/usr/bin/env python3
from __future__ import annotations

import argparse
from typing import Iterable, Optional, Tuple


VALID_TYPES = {"SYSTEM", "PRODUCT", "EXPERIMENT"}


def _normalize(value: Optional[str]) -> str:
    return str(value or "").strip().upper()


def evaluate_guard(
    project_type: str,
    apply_window_status: str,
    approval_status: str,
) -> Tuple[str, str]:
    project_type = _normalize(project_type)
    apply_window_status = _normalize(apply_window_status)
    approval_status = _normalize(approval_status)

    if project_type not in VALID_TYPES:
        return "DENY", "PROJECT_TYPE_UNKNOWN"

    if project_type != "SYSTEM":
        return "ALLOW", "NOT_SYSTEM"

    if apply_window_status != "OPEN":
        return "DENY", f"APPLY_WINDOW_{apply_window_status or 'UNKNOWN'}"
    if approval_status != "APPROVED":
        return "DENY", f"APPROVAL_{approval_status or 'UNKNOWN'}"
    return "ALLOW", "OK"


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory system project guard v1")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--project-type", required=True)
    parser.add_argument("--apply-window-status", required=True)
    parser.add_argument("--approval-status", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    decision, reason = evaluate_guard(
        args.project_type,
        args.apply_window_status,
        args.approval_status,
    )

    print(f"PROJECT_ID={args.project_id}")
    print(f"DECISION={decision}")
    print(f"REASON_CODE={reason}")

    return 0 if decision == "ALLOW" else 1


if __name__ == "__main__":
    raise SystemExit(main())
