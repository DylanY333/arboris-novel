#!/usr/bin/env python3
from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import List, Tuple, Dict

SSOT = Path("docs/contract/tag_to_module_mapping_v1.md")

def sh(cmd: List[str]) -> str:
    return subprocess.check_output(cmd, text=True).strip()

def parse_rules(text: str) -> List[Tuple[re.Pattern, str]]:
    rules: List[Tuple[re.Pattern, str]] = []
    pat_re = re.compile(r"^\s*-\s*Pattern:\s*(.+?)\s*$")
    owner_re = re.compile(r"^\s*-\s*Owner:\s*(Module\d+)\b")
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = pat_re.match(lines[i])
        if m:
            pat = m.group(1).strip()
            owner = None
            for j in range(i+1, min(i+12, len(lines))):
                om = owner_re.match(lines[j])
                if om:
                    owner = om.group(1)
                    break
            if owner:
                rules.append((re.compile(pat), owner))
        i += 1
    if not rules:
        raise SystemExit("FAIL: no mapping rules parsed from SSOT")
    return rules

def map_tag(tag: str, rules: List[Tuple[re.Pattern, str]]) -> str:
    for rx, owner in rules:
        if rx.search(tag):
            return owner
    return "UNMAPPED"

def main() -> int:
    if not SSOT.exists():
        raise SystemExit(f"FAIL: missing SSOT: {SSOT}")

    rules = parse_rules(SSOT.read_text(encoding="utf-8", errors="replace"))
    tags = sh(["git", "tag", "--list"]).splitlines()

    counts: Dict[str, int] = {}
    unmapped: List[str] = []

    for t in tags:
        owner = map_tag(t, rules)
        counts[owner] = counts.get(owner, 0) + 1
        if owner == "UNMAPPED":
            unmapped.append(t)

    print(f"SSOT={SSOT}")
    print(f"TAGS_TOTAL={len(tags)}")
    print(f"UNMAPPED_TAGS={len(unmapped)}")
    for k in sorted(counts.keys()):
        print(f"MAPPED_{k}={counts[k]}")
    if unmapped:
        print("UNMAPPED_LIST_BEGIN")
        for t in unmapped[:200]:
            print(t)
        if len(unmapped) > 200:
            print("... (truncated)")
        print("UNMAPPED_LIST_END")

    print("PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
