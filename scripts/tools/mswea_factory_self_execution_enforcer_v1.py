#!/usr/bin/env python3
from __future__ import annotations

import argparse
from typing import Iterable, Optional, Tuple


VALID_TYPES = {"SYSTEM", "PRODUCT", "EXPERIMENT"}


def _normalize(value: Optional[str]) -> str:
    return str(value or "").strip().upper()


def _to_bool(value: Optional[str]) -> bool:
    normalized = _normalize(value)
    return normalized in {"1", "TRUE", "YES", "PASS", "OK"}


def evaluate_enforcer(
    project_type: str,
    preflight_ok: str,
    apply_window_ok: str,
    approval_ok: str,
) -> Tuple[int, str]:
    project_type = _normalize(project_type)
    if project_type not in VALID_TYPES:
        return 0, "PROJECT_TYPE_UNKNOWN"

    if not _to_bool(preflight_ok):
        return 0, "PREFLIGHT_FAIL"
    if not _to_bool(apply_window_ok):
        return 0, "APPLY_WINDOW_CLOSED"
    if not _to_bool(approval_ok):
        return 0, "APPROVAL_MISSING"

    return 1, "OK"


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory self execution enforcer v1")
    parser.add_argument("--project-type", required=True)
    parser.add_argument("--preflight-ok", required=True)
    parser.add_argument("--apply-window-ok", required=True)
    parser.add_argument("--approval-ok", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    allowed, reason = evaluate_enforcer(
        args.project_type,
        args.preflight_ok,
        args.apply_window_ok,
        args.approval_ok,
    )

    print(f"EXEC_ALLOWED={allowed}")
    print(f"REASON_CODE={reason}")
    return 0 if allowed == 1 else 1


if __name__ == "__main__":
    raise SystemExit(main())
