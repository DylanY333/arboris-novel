#!/usr/bin/env python3
from __future__ import annotations
import re, sys
from pathlib import Path

SSOT=Path("openspec/validators/ns_ux_234_validator_v1.md")
SCAN=[Path("frontend/components/writingdesk"),Path("frontend/services/writingdesk"),
      Path("frontend/components/chat"),Path("frontend/services/chat"),
      Path("backend/app/services"),Path("artifacts/evidence")]
ML,MB,ME="NSUX234:","NSUX234-BEGIN","NSUX234-END"
RULES=[f"V-234-{i:02d}" for i in range(1,11)]
REQ="V-234-10"

def parse(txt:str):
    rules={}
    cur=None
    for ln in txt.splitlines():
        m=re.match(r"^\s*##\s*(V-234-\d{2})\b", ln.strip())
        if m:
            cur=m.group(1); rules[cur]=[]; continue
        b=re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if b and cur in rules:
            t=b.group(1).strip().strip("`")
            if t: rules[cur].append(t)
    for k in RULES:
        if k not in rules or not rules[k]:
            raise SystemExit(f"FAIL: empty/missing token list {k}")
    return rules

def is_ascii(s:str)->bool:
    try: s.encode("ascii"); return True
    except: return False

def iter_files():
    out=[]
    for d in SCAN:
        if not d.exists(): continue
        for p in d.rglob("*"):
            if p.is_file(): out.append(p)
    return out

def main()->int:
    if not SSOT.exists():
        print(f"FAIL: missing SSOT {SSOT}", file=sys.stderr); return 1
    rules=parse(SSOT.read_text(encoding="utf-8", errors="replace"))
    forb=[r for r in RULES if r!=REQ]; req=rules[REQ]
    scanned=0; hits=[]; req_hit=False; inb=False
    counts={r:0 for r in RULES}
    for f in iter_files():
        for i,ln in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            if MB in ln: inb=True
            marked=(ML in ln) or inb
            if marked:
                scanned+=1; low=ln.lower()
                for rid in forb:
                    for tok in rules[rid]:
                        if is_ascii(tok):
                            if tok.lower() in low:
                                hits.append((f,i,rid,tok)); counts[rid]+=1
                        else:
                            if tok in ln:
                                hits.append((f,i,rid,tok)); counts[rid]+=1
                for tok in req:
                    if (tok.lower() in low) if is_ascii(tok) else (tok in ln):
                        req_hit=True; counts[REQ]+=1
            if ME in ln: inb=False

    print(f"SSOT_VALIDATOR={SSOT}")
    print(f"NSUX234_SCANNED_LINES={scanned}")
    for rid in RULES:
        print(f"{rid}_keywords={len(rules[rid])}")
    for rid in RULES:
        print(f"{rid}_count={counts[rid]}")

    if hits:
        print("HITS:")
        for f,i,rid,tok in hits[:200]:
            print(f"{f}:{i}: {rid}: {tok}")
        print("FAIL"); return 1
    if scanned>0 and not req_hit:
        print("FAIL: missing V-234-10 required disclosure"); return 1
    print("PASS"); return 0

if __name__=="__main__":
    sys.exit(main())
