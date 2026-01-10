#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Iterable, Optional


TEMPLATE_VERSION = "v1"


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _template_root() -> Path:
    return _repo_root() / "tools" / "mswea_dist" / "templates" / "factory_v1"


def _copy_tree(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst, dirs_exist_ok=True)


def _export(out_dir: Path) -> None:
    template_root = _template_root()
    if not template_root.exists():
        raise FileNotFoundError(f"missing template root: {template_root}")
    _copy_tree(template_root, out_dir)


def _ensure_dirs(factory_root: Path) -> None:
    for name in ["projects", "artifacts", "dashboards", "cache"]:
        (factory_root / name).mkdir(parents=True, exist_ok=True)


def _import_pack(input_dir: Path, factory_root: Path) -> None:
    registry_template = input_dir / "registry_template_v2.json"
    if not registry_template.exists():
        raise FileNotFoundError(f"missing registry template: {registry_template}")

    factory_root.mkdir(parents=True, exist_ok=True)
    _ensure_dirs(factory_root)

    registry_path = factory_root / "registry.json"
    if not registry_path.exists():
        template_payload = json.loads(registry_template.read_text(encoding="utf-8"))
        registry_path.write_text(
            json.dumps(template_payload, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    template_runbooks = input_dir / "runbooks"
    target_runbooks = factory_root / "runbooks"
    if template_runbooks.exists() and not target_runbooks.exists():
        shutil.copytree(template_runbooks, target_runbooks)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory template pack v1")
    subparsers = parser.add_subparsers(dest="command", required=True)

    export_parser = subparsers.add_parser("export", help="export template pack")
    export_parser.add_argument("--out", required=True)

    import_parser = subparsers.add_parser("import", help="import template pack")
    import_parser.add_argument("--in", dest="input", required=True)
    import_parser.add_argument("--factory-root", required=True)

    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    if args.command == "export":
        out_dir = Path(args.out).expanduser().resolve()
        _export(out_dir)
        print(f"TEMPLATE_PACK_VERSION={TEMPLATE_VERSION}")
        print("EXPORT_OK=1")
        return 0

    input_dir = Path(args.input).expanduser().resolve()
    factory_root = Path(args.factory_root).expanduser().resolve()
    _import_pack(input_dir, factory_root)
    print(f"TEMPLATE_PACK_VERSION={TEMPLATE_VERSION}")
    print("IMPORT_OK=1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
