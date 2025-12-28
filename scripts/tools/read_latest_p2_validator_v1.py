#!/usr/bin/env python3
import argparse
import re
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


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


def parse_keywords(spec_path: Path) -> Dict[str, List[str]]:
    text = spec_path.read_text(encoding="utf-8")
    section = None
    in_codeblock = False
    keywords: Dict[str, List[str]] = {"V-2": [], "V-3": [], "V-6": []}
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.strip().startswith("```"):
            in_codeblock = not in_codeblock
            continue
        if line.startswith("## "):
            if "V-2" in line:
                section = "V-2"
            elif "V-3" in line:
                section = "V-3"
            elif "V-6" in line:
                section = "V-6"
            else:
                section = None
            continue
        if section is None:
            continue
        if in_codeblock:
            item = line.strip()
            if item:
                keywords[section].append(item)
            continue
        if line.lstrip().startswith("- "):
            item = line.lstrip()[2:].strip()
            if item:
                keywords[section].append(item)
    return keywords


def build_patterns(keywords: List[str]) -> List[re.Pattern]:
    patterns = []
    for keyword in keywords:
        if re.fullmatch(r"[A-Za-z0-9_]+", keyword):
            token = r"\b" + re.escape(keyword) + r"\b"
        else:
            token = re.escape(keyword)
        patterns.append(re.compile(token, re.IGNORECASE))
    return patterns


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-Latest P2 validator (static scan)")
    parser.add_argument("--root", default=".", help="repo root")
    parser.add_argument(
        "--validator-spec",
        default="openspec/validators/read_latest_p2_validator_v1.md",
        help="path to validator spec",
    )
    args = parser.parse_args()

    root = Path(args.root).resolve()
    spec_path = (root / args.validator_spec).resolve()
    if not spec_path.is_file():
        print(f"FAIL: missing validator spec: {spec_path}")
        return 1
    targets = [
        root / "frontend" / "components" / "writingdesk",
        root / "frontend" / "services" / "writingdesk",
    ]

    keywords = parse_keywords(spec_path)
    for check_id in ("V-2", "V-3", "V-6"):
        if not keywords.get(check_id):
            print(f"FAIL: empty keyword list for {check_id} in {spec_path}")
            return 1

    checks = [
        {"id": "V-2", "title": "Auto-behavior", "keywords": keywords["V-2"]},
        {"id": "V-3", "title": "Language semantics", "keywords": keywords["V-3"]},
        {"id": "V-6", "title": "P3 leakage", "keywords": keywords["V-6"]},
    ]

    failures = 0
    for check in checks:
        compiled = build_patterns(check["keywords"])
        matches = []
        for path in iter_files(targets):
            for line_no, line in scan_file(path, compiled):
                rel = path.relative_to(root)
                matches.append((rel, line_no, line))
        print(f"{check['id']} keywords={len(check['keywords'])}")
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
