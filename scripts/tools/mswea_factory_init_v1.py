#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from typing import Iterable, Optional


def _write_registry(path: Path, factory_root: Path) -> None:
    payload = {
        "factory_root": str(factory_root),
        "projects": [],
    }
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _ensure_dirs(factory_root: Path) -> None:
    factory_root.mkdir(parents=True, exist_ok=True)
    for name in ("projects", "git_stations", "artifacts", "dashboards"):
        (factory_root / name).mkdir(parents=True, exist_ok=True)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory init v1")
    parser.add_argument("--root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.root).expanduser().resolve()
    _ensure_dirs(factory_root)

    registry_path = factory_root / "registry.json"
    if not registry_path.exists():
        _write_registry(registry_path, factory_root)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
