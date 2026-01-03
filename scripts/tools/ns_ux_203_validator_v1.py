#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

SSOT_PATH = Path("openspec/validators/ns_ux_203_validator_v1.md")
SCAN_DIRS = [
    Path("frontend/components/writingdesk"),
    Path("frontend/services/writingdesk"),
    Path("frontend/components/chat"),
    Path("frontend/services/chat"),
]

MARKER_LINE = "NSUX203:"
MARKER_BEGIN = "NSUX203-BEGIN"
MARKER_END = "NSUX203-END"

RULE_IDS = [f"V-203-{i:02d}" for i in range(1, 11)]
REQUIRED_RULE = "V-203-10"
FORBIDDEN_RULES = {f"V-203-{i:02d}" for i in range(1, 10)}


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

    hdr_re = re.compile(r"^\s*#+\s*(V-203-\d{2})\b")
    starts: Dict[str, int] = {}
    for i, ln in enumerate(lines):
        m = hdr_re.match(ln)
        if m:
            rid = m.group(1)
            if rid in tokens and rid not in starts:
                starts[rid] = i

    for rid in RULE_IDS:
        if rid not in starts:
            raise SystemExit(f"FAIL: missing rule header in SSOT: {rid}")

        start = starts[rid]
        end = len(lines)
        for j in range(start + 1, len(lines)):
            m = hdr_re.match(lines[j])
            if m and m.group(1) in tokens:
                end = j
                break
        section = lines[start:end]

        bullet_re = re.compile(r"^\s*-\s*(.+?)\s*$")
        for ln in section:
            bm = bullet_re.match(ln)
            if not bm:
                continue
            tok = bm.group(1).strip().strip("`").strip()
            if tok:
                tokens[rid].append(tok)

        # de-dup preserve order
        seen = set()
        dedup: List[str] = []
        for t in tokens[rid]:
            if t not in seen:
                seen.add(t)
                dedup.append(t)
        tokens[rid] = dedup

        if not tokens[rid]:
            raise SystemExit(f"FAIL: empty token list for {rid} (SSOT requires non-empty lists)")

    return tokens


def iter_files() -> List[Path]:
    out: List[Path] = []
    for d in SCAN_DIRS:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file():
                if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip"}:
                    continue
                out.append(p)
    return out


def scan_file(p: Path, tokens: Dict[str, List[str]]) -> Tuple[int, List[Hit], Dict[str, int]]:
    text = p.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    in_block = False
    scanned = 0
    hits: List[Hit] = []
    counts: Dict[str, int] = {rid: 0 for rid in tokens.keys()}

    for idx, ln in enumerate(lines, start=1):
        if MARKER_BEGIN in ln:
            in_block = True

        marked = (MARKER_LINE in ln) or in_block
        if marked:
            scanned += 1
            ln_lower = ln.lower()
            for rid, toks in tokens.items():
                for tok in toks:
                    if is_ascii(tok):
                        if tok.lower() in ln_lower:
                            hits.append(Hit(str(p), idx, rid, tok))
                            counts[rid] += 1
                    else:
                        if tok in ln:
                            hits.append(Hit(str(p), idx, rid, tok))
                            counts[rid] += 1

        if MARKER_END in ln:
            in_block = False

    return scanned, hits, counts


def main() -> int:
    if not SSOT_PATH.exists():
        print(f"FAIL: SSOT not found: {SSOT_PATH}", file=sys.stderr)
        return 1

    ssot_text = SSOT_PATH.read_text(encoding="utf-8", errors="replace")
    tokens = parse_ssot(ssot_text)

    total_scanned = 0
    agg_counts: Dict[str, int] = {rid: 0 for rid in RULE_IDS}
    all_hits: List[Hit] = []

    for f in iter_files():
        scanned, hits, counts = scan_file(f, tokens)
        total_scanned += scanned
        all_hits.extend(hits)
        for rid in RULE_IDS:
            agg_counts[rid] += counts[rid]

    print(f"SSOT_VALIDATOR={SSOT_PATH}")
    print(f"NSUX203_SCANNED_LINES={total_scanned}")
    for rid in RULE_IDS:
        print(f"{rid}_keywords={len(tokens[rid])}")
    for rid in RULE_IDS:
        print(f"{rid}_count={agg_counts[rid]}")

    if all_hits:
        print("HITS:")
        all_hits.sort(key=lambda h: (h.path, h.line_no, h.rule_id, h.token))
        for h in all_hits:
            print(f"{h.path}:{h.line_no}: {h.rule_id}: {h.token}")

    required_hits = [h for h in all_hits if h.rule_id == REQUIRED_RULE]
    forbidden_hits = [h for h in all_hits if h.rule_id in FORBIDDEN_RULES]

    if forbidden_hits:
        print("FAIL")
        return 1

    if total_scanned > 0 and not required_hits:
        print("FAIL: missing required exit declaration (V-203-10)")
        return 1

    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
