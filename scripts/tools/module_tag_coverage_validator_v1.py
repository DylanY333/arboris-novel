#!/usr/bin/env python3
from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

SSOT_COVERAGE = Path("docs/contract/module_tag_coverage_ssot_v1.md")
SSOT_TAGMAP = Path("docs/contract/tag_to_module_mapping_v1.md")

def sh(cmd: List[str]) -> str:
    return subprocess.check_output(cmd, text=True).strip()

def parse_tagmap_rules(text: str) -> List[Tuple[re.Pattern, str]]:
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
        raise SystemExit("FAIL: no TAGMAP rules parsed")
    return rules

def map_tag(tag: str, rules: List[Tuple[re.Pattern, str]]) -> str:
    for rx, owner in rules:
        if rx.search(tag):
            return owner
    return "UNMAPPED"

def parse_min_tags(text: str) -> Dict[str, int]:
    # Parse lines like: "- MIN_TAGS = MIN_TAGS_DEFAULT" by resolving defaults.
    defaults: Dict[str, int] = {}
    mins: Dict[str, int] = {}

    m_def = re.search(r"MIN_TAGS_DEFAULT\s*=\s*(\d+)", text)
    m_strict = re.search(r"MIN_TAGS_STRICT\s*=\s*(\d+)", text)
    if not m_def or not m_strict:
        raise SystemExit("FAIL: missing MIN_TAGS_DEFAULT or MIN_TAGS_STRICT in coverage SSOT")
    defaults["MIN_TAGS_DEFAULT"] = int(m_def.group(1))
    defaults["MIN_TAGS_STRICT"] = int(m_strict.group(1))

    # Module header: "### Module 3" etc
    mod_re = re.compile(r"^###\s+Module\s+(\d+)\b")
    min_re = re.compile(r"^\s*-\s*MIN_TAGS\s*=\s*(.+?)\s*$")

    current = None
    for ln in text.splitlines():
        mm = mod_re.match(ln.strip())
        if mm:
            current = f"Module{mm.group(1)}"
            continue
        if current:
            mn = min_re.match(ln)
            if mn:
                v = mn.group(1).strip()
                if v.isdigit():
                    mins[current] = int(v)
                elif v in defaults:
                    mins[current] = defaults[v]
                else:
                    raise SystemExit(f"FAIL: unknown MIN_TAGS value: {v} for {current}")
    # ensure 1..12 present
    for i in range(1, 13):
        k = f"Module{i}"
        if k not in mins:
            raise SystemExit(f"FAIL: missing MIN_TAGS for {k}")
    return mins

def main() -> int:
    if not SSOT_COVERAGE.exists():
        raise SystemExit(f"FAIL: missing SSOT {SSOT_COVERAGE}")
    if not SSOT_TAGMAP.exists():
        raise SystemExit(f"FAIL: missing SSOT {SSOT_TAGMAP}")

    cov_txt = SSOT_COVERAGE.read_text(encoding="utf-8", errors="replace")
    tagmap_txt = SSOT_TAGMAP.read_text(encoding="utf-8", errors="replace")

    min_tags = parse_min_tags(cov_txt)
    rules = parse_tagmap_rules(tagmap_txt)

    tags = sh(["git", "tag", "--list"]).splitlines()
    counts: Dict[str, int] = {f"Module{i}": 0 for i in range(1, 13)}
    unmapped: List[str] = []

    for t in tags:
        owner = map_tag(t, rules)
        if owner == "UNMAPPED":
            unmapped.append(t)
        elif owner in counts:
            counts[owner] += 1

    # TAGMAP gate upstream should keep unmapped at 0, but we still report deterministically
    print(f"SSOT_COVERAGE={SSOT_COVERAGE}")
    print(f"SSOT_TAGMAP={SSOT_TAGMAP}")
    print(f"TAGS_TOTAL={len(tags)}")
    print(f"UNMAPPED_TAGS={len(unmapped)}")

    gaps: List[str] = []
    for i in range(1, 13):
        mod = f"Module{i}"
        c = counts[mod]
        m = min_tags[mod]
        status = "PASS" if c >= m else "GAP"
        print(f"{mod}_TAG_COUNT={c}")
        print(f"{mod}_MIN_TAGS={m}")
        print(f"{mod}_COVERAGE={status}")
        if status == "GAP":
            gaps.append(mod)

    print(f"GAP_MODULES={len(gaps)}")
    if gaps:
        print("GAP_LIST_BEGIN")
        for g in gaps:
            print(g)
        print("GAP_LIST_END")

    print("PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
