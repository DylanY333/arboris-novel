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


def _write_outputs(out_dir: Path, payload: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    plan_json = out_dir / "plan.json"
    plan_md = out_dir / "plan.md"

    plan_json.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# Execution Plan v1",
        "",
        f"DESCRIPTOR_ID={payload.get('descriptor_id')}",
        "PLAN_VERSION=v1",
        f"PLAN_CLASS={payload.get('execution_class')}",
        f"PLAN_RESULT={payload.get('plan_result')}",
    ]
    plan_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA descriptor compile v1")
    parser.add_argument("--descriptor", required=True)
    parser.add_argument("--out-dir", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    payload = load_descriptor(args.descriptor)
    ok, errors = validate_descriptor(payload)

    plan_payload = {
        "schema_version": "execution_plan_v1",
        "descriptor_id": payload.get("descriptor_id"),
        "execution_class": payload.get("execution_class"),
        "risk_level": payload.get("risk_level"),
        "constraints": payload.get("constraints"),
        "plan_result": "PASS" if ok else "FAIL",
        "errors": errors,
    }

    _write_outputs(Path(args.out_dir).expanduser().resolve(), plan_payload)

    print(f"DESCRIPTOR_ID={plan_payload['descriptor_id']}")
    print("PLAN_VERSION=v1")
    print(f"PLAN_CLASS={plan_payload['execution_class']}")
    print(f"PLAN_RESULT={plan_payload['plan_result']}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
