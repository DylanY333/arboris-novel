#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, Optional, Tuple


VALID_TYPES = {"SYSTEM", "PRODUCT", "EXPERIMENT"}


def _load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _normalize_type(value: Optional[str]) -> str:
    if not value:
        return "UNKNOWN"
    normalized = str(value).strip().upper()
    return normalized if normalized in VALID_TYPES else "UNKNOWN"


def resolve_project_type(registry: dict, project_id: str) -> Tuple[str, str]:
    for entry in registry.get("projects", []):
        if str(entry.get("project_id", "")) == project_id:
            project_type = _normalize_type(entry.get("type"))
            if project_type == "UNKNOWN":
                return project_type, "PROJECT_TYPE_INVALID"
            return project_type, "OK"
    return "UNKNOWN", "PROJECT_NOT_FOUND"


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory project type resolver v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--project-id", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    registry = _load_registry(factory_root / "registry.json")

    project_type, reason = resolve_project_type(registry, args.project_id)

    print(f"PROJECT_ID={args.project_id}")
    print(f"PROJECT_TYPE={project_type}")
    print(f"REASON_CODE={reason}")

    return 0 if project_type in VALID_TYPES else 1


if __name__ == "__main__":
    raise SystemExit(main())
