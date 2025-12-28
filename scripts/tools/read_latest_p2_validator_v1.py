#!/usr/bin/env python3
import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple


def iter_files(paths: Iterable[Path]) -> Iterable[Path]:
    for base in paths:
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file():
                yield path


def scan_file(path: Path, patterns: List[re.Pattern]) -> List[Tuple[int, str]]:
    hits: List[Tuple[int, str]] = []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="utf-8", errors="ignore")
    for idx, line in enumerate(text.splitlines(), start=1):
        for pattern in patterns:
            if pattern.search(line):
                hits.append((idx, line.strip()))
                break
    return hits


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-Latest P2 validator (static scan)")
    parser.add_argument("--root", default=".", help="repo root")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    targets = [
        root / "frontend" / "components" / "writingdesk",
        root / "frontend" / "services" / "writingdesk",
    ]

    checks = [
        {
            "id": "V-2",
            "title": "Auto-behavior",
            "patterns": [
                r"\bautoSwitch\b",
                r"\bforceSwitch\b",
                r"\bautoSelect\b",
                r"\bforceSelect\b",
                r"\bautoFallbackToLatest\b",
                r"\bforceLatest\b",
                r"setSelectedSnapshotId\s*\(",
            ],
        },
        {
            "id": "V-3",
            "title": "Language semantics",
            "patterns": [
                r"\brecommended\b",
                r"\bshould\b",
                r"\bmust\b",
                r"立即",
                r"马上",
                r"強制",
                r"强制",
            ],
        },
        {
            "id": "V-6",
            "title": "P3 leakage",
            "patterns": [
                r"\bscore\b",
                r"\branking\b",
                r"best version",
                r"\bnudge\b",
                r"\bpersuasion\b",
                r"\bcompliance\b",
            ],
        },
    ]

    failures = 0
    for check in checks:
        compiled = [re.compile(pat, re.IGNORECASE) for pat in check["patterns"]]
        matches = []
        for path in iter_files(targets):
            for line_no, line in scan_file(path, compiled):
                rel = path.relative_to(root)
                matches.append((rel, line_no, line))
        if matches:
            failures += 1
            print(f"{check['id']} {check['title']}: FAIL")
            for rel, line_no, line in matches:
                print(f"  - {rel}:{line_no}: {line}")
        else:
            print(f"{check['id']} {check['title']}: PASS")

    if failures:
        print(f"FAIL: {failures} check(s) failed")
        return 1

    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
