#!/usr/bin/env python3
"""
Guard against bypassing the Universe Pack Loader per NS-WB-016: Universe packs
must flow through the loader/normalizer entry points before downstream use.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Iterable, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_APP = REPO_ROOT / "backend" / "app"

# Only loader/normalizer may reference raw pack payloads.
ALLOWED_RELATIVE = {
    Path("backend/app/services/worldbook/universe_pack_loader.py"),
    Path("backend/app/services/worldbook/world_knowledge_normalizer.py"),
}

# Simple heuristics for raw pack access; intentionally strict to catch direct reads.
FORBIDDEN_PATTERNS = [
    re.compile(r"universe[_-]?packs?/", re.IGNORECASE),
    re.compile(r"pack\\.json", re.IGNORECASE),
    re.compile(r"raw\\s+universe\\s+pack", re.IGNORECASE),
]


def iter_python_files(base: Path) -> Iterable[Path]:
    if not base.exists():
        return []
    return (path for path in base.rglob("*.py") if path.is_file())


def find_bypass_violations(
    base_dir: Path = BACKEND_APP, extra_files: Iterable[Path] | None = None
) -> List[Tuple[Path, str]]:
    violations: List[Tuple[Path, str]] = []
    files = list(iter_python_files(base_dir))
    if extra_files:
        files.extend(extra_files)

    for path in files:
        try:
            rel = path.relative_to(REPO_ROOT) if path.is_absolute() else path
        except ValueError:
            rel = path
        if rel in ALLOWED_RELATIVE:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for pattern in FORBIDDEN_PATTERNS:
            match = pattern.search(content)
            if match:
                violations.append((rel, match.group().strip()))
                break
    return violations


def main() -> int:
    violations = find_bypass_violations()
    if violations:
        print("Universe Pack bypass patterns detected (should route through loader):")
        for path, snippet in violations:
            print(f"- {path}: {snippet}")
        return 1

    print("Universe Pack bypass guard passed (only loader/normalizer touch raw packs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
