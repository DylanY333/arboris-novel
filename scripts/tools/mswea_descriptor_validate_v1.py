#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable, Optional

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from tools.mswea.mswea_core.decoupling.descriptor_schema_v1 import (
    load_descriptor,
    validate_descriptor,
)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA descriptor validate v1")
    parser.add_argument("--descriptor", required=True)
    parser.add_argument("--report")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    payload = load_descriptor(args.descriptor)
    ok, errors = validate_descriptor(payload)

    if args.report:
        report_path = Path(args.report).expanduser().resolve()
        report_payload = {
            "schema_version": "descriptor_validation_v1",
            "descriptor_id": payload.get("descriptor_id"),
            "valid": ok,
            "errors": errors,
        }
        report_path.write_text(
            json.dumps(report_payload, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    print("DESCRIPTOR_SCHEMA_VERSION=v1")
    print(f"DESCRIPTOR_VALID={int(ok)}")
    print(f"DESCRIPTOR_ERRORS={len(errors)}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
