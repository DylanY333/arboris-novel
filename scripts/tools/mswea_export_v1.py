#!/usr/bin/env python3
import argparse
import os
import shutil
import sys
from pathlib import Path


def _iter_files(root: Path):
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        files = sorted(files)
        yield Path(base), dirs, files


def _copy_tree(source: Path, dest: Path) -> None:
    for base, dirs, files in _iter_files(source):
        rel = base.relative_to(source)
        target_base = dest / rel
        target_base.mkdir(parents=True, exist_ok=True)
        shutil.copystat(base, target_base, follow_symlinks=False)
        for name in files:
            if name == ".git":
                continue
            src_path = base / name
            if ".git" in src_path.parts:
                continue
            dst_path = target_base / name
            shutil.copy2(src_path, dst_path, follow_symlinks=False)


def _ensure_clean_output(path: Path, force: bool) -> None:
    if path.exists():
        if not force:
            raise FileExistsError(f"Output path already exists: {path}")
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def _write_export_version(path: Path, version: str) -> None:
    (path / "EXPORT_VERSION.txt").write_text(version + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Export MSWEA distribution tree.")
    parser.add_argument("--source", required=True, help="Source subtree (e.g., tools/mswea_dist)")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument("--version", default=None, help="Optional export version")
    parser.add_argument("--force", action="store_true", help="Overwrite existing output directory")
    args = parser.parse_args()

    source = Path(args.source).resolve()
    out = Path(args.out).resolve()

    if not source.exists():
        print(f"SOURCE_NOT_FOUND={source}")
        return 1

    _ensure_clean_output(out, args.force)
    _copy_tree(source, out)

    if args.version:
        _write_export_version(out, args.version)

    return 0


if __name__ == "__main__":
    sys.exit(main())
