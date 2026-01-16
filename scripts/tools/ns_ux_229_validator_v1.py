#!/usr/bin/env python3
from pathlib import Path
import re, sys
SSOT=Path("openspec/validators/ns_ux_229_validator_v1.md")
SCAN=[Path("frontend"),Path("backend"),Path("artifacts/evidence")]
ML,MB,ME="NSUX229:","NSUX229-BEGIN","NSUX229-END"

def parse(txt):
    r={};cur=None
    for l in txt.splitlines():
        m=re.match(r"^##\s*(V-229-\d{2})",l)
        if m: cur=m.group(1); r[cur]=[]; continue
        b=re.match(r"^\s*-\s*(.+)$",l)
        if b and cur: r[cur].append(b.group(1))
    return r

def main():
    t=parse(SSOT.read_text(encoding="utf-8", errors="replace"))
    forb=[k for k in t if k!="V-229-10"]; req=t["V-229-10"]
    sc=0; hit=False; inb=False; hits=[]
    for d in SCAN:
        if not d.exists(): continue
        for p in d.rglob("*"):
            if not p.is_file(): continue
            for i,l in enumerate(p.read_text(errors="ignore").splitlines(),1):
                if MB in l: inb=True
                if (ML in l) or inb:
                    sc+=1; low=l.lower()
                    for k in forb:
                        for tok in t[k]:
                            if tok.lower() in low:
                                hits.append((p,i,k,tok))
                    for tok in req:
                        if tok.lower() in low: hit=True
                if ME in l: inb=False
    print(f"NSUX229_SCANNED_LINES={sc}")
    if hits:
        for h in hits: print(*h)
        print("FAIL"); return 1
    if sc>0 and not hit:
        print("FAIL: missing disclosure"); return 1
    print("PASS"); return 0
if __name__=="__main__": sys.exit(main())
