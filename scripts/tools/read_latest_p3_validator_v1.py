#!/usr/bin/env python3
import argparse
import re
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


RULE_IDS = [
    "V-1",
    "V-2",
    "V-3",
    "V-4",
    "V-5",
    "V-6",
    "V-7",
    "V-8",
    "V-9",
    "V-10",
]


def iter_files(paths: Iterable[Path]) -> Iterable[Path]:
    for base in paths:
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file():
                yield path


def scan_file(path: Path, patterns: List[Tuple[str, re.Pattern]]) -> List[Tuple[int, str, str]]:
    hits: List[Tuple[int, str, str]] = []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="utf-8", errors="ignore")
    for idx, line in enumerate(text.splitlines(), start=1):
        for keyword, pattern in patterns:
            if pattern.search(line):
                hits.append((idx, keyword, line.strip()))
                break
    return hits


def parse_keywords(spec_path: Path) -> Dict[str, List[str]]:
    text = spec_path.read_text(encoding="utf-8")
    section = None
    in_codeblock = False
    keywords: Dict[str, List[str]] = {rule_id: [] for rule_id in RULE_IDS}
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.strip().startswith("```"):
            in_codeblock = not in_codeblock
            continue
        if line.startswith("## "):
            section = None
            for rule_id in RULE_IDS:
                if re.search(rf"\b{re.escape(rule_id)}\b", line):
                    section = rule_id
                    break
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


def build_patterns(keywords: List[str]) -> List[Tuple[str, re.Pattern]]:
    patterns: List[Tuple[str, re.Pattern]] = []
    for keyword in keywords:
        if re.fullmatch(r"[A-Za-z0-9_]+", keyword):
            token = r"\b" + re.escape(keyword) + r"\b"
        else:
            token = re.escape(keyword)
        patterns.append((keyword, re.compile(token, re.IGNORECASE)))
    return patterns


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-Latest P3 validator (static scan)")
    parser.add_argument("--root", default=".", help="repo root")
    parser.add_argument(
        "--validator-spec",
        default="openspec/validators/read_latest_p3_validator_v1.md",
        help="path to validator spec",
    )
    args = parser.parse_args()

    root = Path(args.root).resolve()
    spec_path = (root / args.validator_spec).resolve()
    print(f"SSOT_VALIDATOR={args.validator_spec}")
    if not spec_path.is_file():
        print(f"FAIL: missing validator spec: {spec_path}")
        return 1

    targets = [
        root / "frontend" / "components" / "writingdesk",
        root / "frontend" / "services" / "writingdesk",
    ]

    keywords = parse_keywords(spec_path)
    for rule_id in RULE_IDS:
        if not keywords.get(rule_id):
            print(f"FAIL: empty keyword list for {rule_id} in {spec_path}")
            return 1

    failures = 0
    for rule_id in RULE_IDS:
        rule_keywords = keywords[rule_id]
        patterns = build_patterns(rule_keywords)
        matches = []
        for path in iter_files(targets):
            for line_no, keyword, line in scan_file(path, patterns):
                rel = path.relative_to(root)
                matches.append((rel, line_no, keyword, line))
        print(f"{rule_id} keywords={len(rule_keywords)}")
        if matches:
            failures += 1
            print(f"{rule_id} FAIL")
            for rel, line_no, keyword, line in matches:
                print(f"  - {rel}:{line_no}: {rule_id}: {keyword}: {line}")
        else:
            print(f"{rule_id} PASS")

    if failures:
        print(f"FAIL: {failures} check(s) failed")
        return 1

    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
