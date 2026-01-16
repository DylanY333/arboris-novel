#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

SSOT = Path("openspec/validators/ns_ux_215_validator_v1.md")
SCAN_DIRS = [
    Path("frontend/components/writingdesk"),
    Path("frontend/services/writingdesk"),
    Path("frontend/components/chat"),
    Path("frontend/services/chat"),
    Path("backend/app/services"),
    Path("artifacts/evidence"),
]

MARKER_LINE = "NSUX215:"
MARKER_BEGIN = "NSUX215-BEGIN"
MARKER_END = "NSUX215-END"

RULE_IDS = [f"V-215-{i:02d}" for i in range(1, 11)]
REQUIRED_RULE = "V-215-10"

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
    lines = text.splitlines()
    tokens: Dict[str, List[str]] = {rid: [] for rid in RULE_IDS}

    hdr_re = re.compile(r"^\s*###\s*(V-215-\d{2})\b")
    cur = None
    for ln in lines:
        hm = hdr_re.match(ln)
        if hm:
            cur = hm.group(1)
            continue
        bm = re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if bm and cur in tokens:
            tok = bm.group(1).strip().strip("`").strip()
            if tok:
                tokens[cur].append(tok)

    # require non-empty lists per rule
    for rid in RULE_IDS:
        if not tokens[rid]:
            raise SystemExit(f"FAIL: empty token list for {rid}")

    # de-dup preserve order
    for rid in RULE_IDS:
        seen = set()
        out: List[str] = []
        for t in tokens[rid]:
            if t not in seen:
                seen.add(t)
                out.append(t)
        tokens[rid] = out

    return tokens

def iter_files() -> List[Path]:
    out: List[Path] = []
    for d in SCAN_DIRS:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file():
                # skip obvious binaries
                if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip"}:
                    continue
                out.append(p)
    return out

def scan_file(p: Path, tokens: Dict[str, List[str]]) -> Tuple[int, List[Hit], Dict[str, int], bool]:
    text = p.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    in_block = False
    scanned = 0
    hits: List[Hit] = []
    counts: Dict[str, int] = {rid: 0 for rid in RULE_IDS}
    req_hit = False

    for idx, ln in enumerate(lines, start=1):
        if MARKER_BEGIN in ln:
            in_block = True

        marked = (MARKER_LINE in ln) or in_block
        if marked:
            scanned += 1
            low = ln.lower()
            for rid, toks in tokens.items():
                for tok in toks:
                    if is_ascii(tok):
                        if tok.lower() in low:
                            hits.append(Hit(str(p), idx, rid, tok))
                            counts[rid] += 1
                            if rid == REQUIRED_RULE:
                                req_hit = True
                    else:
                        if tok in ln:
                            hits.append(Hit(str(p), idx, rid, tok))
                            counts[rid] += 1
                            if rid == REQUIRED_RULE:
                                req_hit = True

        if MARKER_END in ln:
            in_block = False

    return scanned, hits, counts, req_hit

def main() -> int:
    if not SSOT.exists():
        print(f"FAIL: SSOT not found: {SSOT}", file=sys.stderr)
        return 1

    ssot_text = SSOT.read_text(encoding="utf-8", errors="replace")
    tokens = parse_ssot(ssot_text)

    total_scanned = 0
    agg_counts: Dict[str, int] = {rid: 0 for rid in RULE_IDS}
    all_hits: List[Hit] = []
    any_req_hit = False

    for f in iter_files():
        scanned, hits, counts, req_hit = scan_file(f, tokens)
        total_scanned += scanned
        any_req_hit = any_req_hit or req_hit
        all_hits.extend(hits)
        for rid in RULE_IDS:
            agg_counts[rid] += counts[rid]

    print(f"SSOT_VALIDATOR={SSOT}")
    print(f"NSUX215_SCANNED_LINES={total_scanned}")
    for rid in RULE_IDS:
        print(f"{rid}_keywords={len(tokens[rid])}")
    for rid in RULE_IDS:
        print(f"{rid}_count={agg_counts[rid]}")

    # FAIL if any forbidden hits (01..09)
    failing_hits = [h for h in all_hits if h.rule_id != REQUIRED_RULE]
    if all_hits:
        print("HITS:")
        all_hits.sort(key=lambda h: (h.path, h.line_no, h.rule_id, h.token))
        for h in all_hits[:200]:
            print(f"{h.path}:{h.line_no}: {h.rule_id}: {h.token}")

    if failing_hits:
        print("FAIL")
        return 1

    if total_scanned > 0 and not any_req_hit:
        print("FAIL: missing V-215-10 required termination disclaimer token")
        return 1

    print("PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
