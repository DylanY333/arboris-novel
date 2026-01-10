#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence


PATTERNS = (
    r"\bgit\s+(merge|checkout|push|reset|rebase|commit)\b",
    r"\b(rm|mv|chmod|chown)\b",
    r"\bsudo\b",
    r"\|",
    r"\>\>?",
    r"\<",
    r"\$\([^\n]+\)",
    r"`[^\n]+`",
)

ALLOWED_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".patch", ".diff", ".log"}


@dataclass(frozen=True)
class Match:
    path: str
    line_no: int
    pattern: str
    line: str


def _compile_patterns() -> List[re.Pattern[str]]:
    return [re.compile(pattern, re.IGNORECASE) for pattern in PATTERNS]


def _iter_files(paths: Sequence[Path]) -> Iterable[Path]:
    for path in paths:
        if path.is_dir():
            for child in sorted(path.rglob("*")):
                if child.is_file() and child.suffix in ALLOWED_SUFFIXES:
                    yield child
        elif path.is_file():
            yield path


def _scan_text(text: str, label: str, patterns: Sequence[re.Pattern[str]]) -> List[Match]:
    matches: List[Match] = []
    for idx, line in enumerate(text.splitlines(), start=1):
        for pattern in patterns:
            if pattern.search(line):
                matches.append(Match(label, idx, pattern.pattern, line.strip()))
    return matches


def _scan_paths(paths: Sequence[Path], patterns: Sequence[re.Pattern[str]]) -> List[Match]:
    matches: List[Match] = []
    for path in _iter_files(paths):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        matches.extend(_scan_text(text, str(path), patterns))
    return matches


def _write_report(report_path: Optional[Path], matches: List[Match]) -> None:
    if not report_path:
        return
    payload = {
        "schema_version": "boundary_check_v1",
        "violations": [
            {
                "path": match.path,
                "line": match.line_no,
                "pattern": match.pattern,
                "content": match.line,
            }
            for match in matches
        ],
    }
    report_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA agent boundary check v1")
    parser.add_argument("--path", action="append", default=[])
    parser.add_argument("--text")
    parser.add_argument("--report")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    patterns = _compile_patterns()

    matches: List[Match] = []
    if args.text:
        matches.extend(_scan_text(args.text, "<text>", patterns))
    if args.path:
        paths = [Path(value).expanduser() for value in args.path]
        matches.extend(_scan_paths(paths, patterns))

    _write_report(Path(args.report).expanduser() if args.report else None, matches)

    print("BOUNDARY_CHECK_VERSION=v1")
    print(f"BOUNDARY_VIOLATIONS={len(matches)}")
    print(f"BOUNDARY_RESULT={'FAIL' if matches else 'PASS'}")
    return 1 if matches else 0


if __name__ == "__main__":
    raise SystemExit(main())
