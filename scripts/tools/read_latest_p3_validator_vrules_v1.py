#!/usr/bin/env python3
from __future__ import annotations
import re, sys
from pathlib import Path

SSOT = Path("openspec/validators/read_latest_p3_validator_vrules_v1.md")
SCAN_DIRS = [Path("frontend/components/writingdesk"), Path("frontend/services/writingdesk")]

def parse_tokens(text: str) -> list[str]:
    toks=[]
    for ln in text.splitlines():
        m=re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if not m: 
            continue
        t=m.group(1).strip()
        if t and not t.startswith("#"):
            toks.append(t)
    # dedup
    out=[]
    seen=set()
    for t in toks:
        if t not in seen:
            seen.add(t); out.append(t)
    return out

def main()->int:
    if not SSOT.exists():
        print(f"FAIL: missing SSOT: {SSOT}", file=sys.stderr)
        return 1
    tokens=parse_tokens(SSOT.read_text(encoding="utf-8", errors="replace"))
    if not tokens:
        print("FAIL: empty token list", file=sys.stderr)
        return 1

    counts={t:0 for t in tokens}
    hits=[]
    for d in SCAN_DIRS:
        if not d.exists(): 
            continue
        for p in d.rglob("*"):
            if not p.is_file(): 
                continue
            txt=p.read_text(encoding="utf-8", errors="replace")
            for i,ln in enumerate(txt.splitlines(), start=1):
                for t in tokens:
                    if t in ln:
                        counts[t]+=1
                        hits.append((str(p), i, t))
    print(f"SSOT_VRULES={SSOT}")
    for t in tokens:
        print(f"{t}_count={counts[t]}")
    if hits:
        print("HITS:")
        for p,i,t in hits[:200]:
            print(f"{p}:{i}: {t}")
        print("FAIL")
        return 1
    print("PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
