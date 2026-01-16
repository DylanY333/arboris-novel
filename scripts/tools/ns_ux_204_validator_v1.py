#!/usr/bin/env python3
from __future__ import annotations
import re, sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

SSOT = Path("openspec/validators/ns_ux_204_validator_v1.md")
SCAN_DIRS = [
    Path("frontend/components/writingdesk"),
    Path("frontend/services/writingdesk"),
    Path("frontend/components/chat"),
    Path("frontend/services/chat"),
    Path("backend/app/services"),
    Path("artifacts/evidence"),
]
MARKER_LINE = "NSUX204:"
MARKER_BEGIN = "NSUX204-BEGIN"
MARKER_END = "NSUX204-END"

RULE_IDS = [f"V-204-{i:02d}" for i in range(1, 11)]
REQUIRED_RULE = "V-204-10"

@dataclass(frozen=True)
class Hit:
    path: str
    line_no: int
    rule_id: str
    token: str

def is_ascii(s: str) -> bool:
    try:
        s.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False

def parse_ssot(text: str) -> Dict[str, List[str]]:
    rules: Dict[str, List[str]] = {rid: [] for rid in RULE_IDS}
    hdr = re.compile(r"^##\s*(V-204-\d{2})\b")
    cur = None
    for ln in text.splitlines():
        m = hdr.match(ln.strip())
        if m:
            cur = m.group(1)
            continue
        bm = re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if bm and cur in rules:
            t = bm.group(1).strip().strip("`")
            if t:
                rules[cur].append(t)
    for rid in RULE_IDS:
        if not rules[rid]:
            raise SystemExit(f"FAIL: empty token list for {rid}")
    # dedup preserve order
    for rid in RULE_IDS:
        seen=set(); out=[]
        for t in rules[rid]:
            if t not in seen:
                seen.add(t); out.append(t)
        rules[rid]=out
    return rules

def iter_files() -> List[Path]:
    out: List[Path] = []
    for d in SCAN_DIRS:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file():
                out.append(p)
    return out

def scan_file(p: Path, rules: Dict[str, List[str]]) -> Tuple[int, List[Hit], Dict[str,int]]:
    txt = p.read_text(encoding="utf-8", errors="replace")
    lines = txt.splitlines()
    in_block=False
    scanned=0
    hits: List[Hit]=[]
    counts={rid:0 for rid in rules.keys()}
    for idx, ln in enumerate(lines, start=1):
        if MARKER_BEGIN in ln:
            in_block=True
        marked = (MARKER_LINE in ln) or in_block
        if marked:
            scanned += 1
            low = ln.lower()
            for rid, toks in rules.items():
                for tok in toks:
                    if is_ascii(tok):
                        if tok.lower() in low:
                            hits.append(Hit(str(p), idx, rid, tok))
                            counts[rid]+=1
                    else:
                        if tok in ln:
                            hits.append(Hit(str(p), idx, rid, tok))
                            counts[rid]+=1
        if MARKER_END in ln:
            in_block=False
    return scanned, hits, counts

def main() -> int:
    if not SSOT.exists():
        print(f"FAIL: missing SSOT: {SSOT}", file=sys.stderr)
        return 1
    rules = parse_ssot(SSOT.read_text(encoding="utf-8", errors="replace"))

    total_scanned=0
    agg={rid:0 for rid in RULE_IDS}
    all_hits: List[Hit]=[]

    for f in iter_files():
        scanned, hits, counts = scan_file(f, rules)
        total_scanned += scanned
        all_hits.extend(hits)
        for rid in RULE_IDS:
            agg[rid] += counts[rid]

    print(f"SSOT_VALIDATOR={SSOT}")
    print(f"NSUX204_SCANNED_LINES={total_scanned}")
    for rid in RULE_IDS:
        print(f"{rid}_keywords={len(rules[rid])}")
    for rid in RULE_IDS:
        print(f"{rid}_count={agg[rid]}")

    # failing hits are V-204-01..09
    failing = [h for h in all_hits if h.rule_id != REQUIRED_RULE]
    req_hits = [h for h in all_hits if h.rule_id == REQUIRED_RULE]

    if all_hits:
        print("HITS:")
        all_hits.sort(key=lambda h: (h.path, h.line_no, h.rule_id, h.token))
        for h in all_hits[:200]:
            print(f"{h.path}:{h.line_no}: {h.rule_id}: {h.token}")

    if failing:
        print("FAIL")
        return 1

    if total_scanned > 0 and not req_hits:
        print("FAIL: missing V-204-10 required disclosure token")
        return 1

    print("PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
