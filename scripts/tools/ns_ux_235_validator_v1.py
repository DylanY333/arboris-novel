#!/usr/bin/env python3
from __future__ import annotations
import re, sys
from pathlib import Path
SSOT=Path("openspec/validators/ns_ux_235_validator_v1.md")
SCAN=[Path("frontend/components/writingdesk"),Path("frontend/services/writingdesk"),
      Path("frontend/components/chat"),Path("frontend/services/chat"),
      Path("backend/app/services"),Path("artifacts/evidence")]
ML,MB,ME="NSUX235:","NSUX235-BEGIN","NSUX235-END"
RULES=[f"V-235-{i:02d}" for i in range(1,11)]
REQ="V-235-10"

def parse(txt:str):
    r={};cur=None
    for ln in txt.splitlines():
        m=re.match(r"^##\s*(V-235-\d{2})\b", ln.strip())
        if m: cur=m.group(1); r[cur]=[]; continue
        b=re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if b and cur in r:
            t=b.group(1).strip()
            if t: r[cur].append(t)
    for k in RULES:
        if k not in r or not r[k]:
            raise SystemExit(f"FAIL: empty/missing token list {k}")
    return r

def is_ascii(s:str)->bool:
    try: s.encode("ascii"); return True
    except: return False

def files():
    out=[]
    for d in SCAN:
        if not d.exists(): continue
        for p in d.rglob("*"):
            if p.is_file(): out.append(p)
    return out

def main()->int:
    t=parse(SSOT.read_text(encoding="utf-8", errors="replace"))
    forb=[k for k in RULES if k!=REQ]; req=t[REQ]
    sc=0; req_hit=False; inb=False; hits=[]
    for f in files():
        for i,ln in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(),1):
            if MB in ln: inb=True
            if (ML in ln) or inb:
                sc+=1; low=ln.lower()
                for k in forb:
                    for tok in t[k]:
                        ok = (tok.lower() in low) if is_ascii(tok) else (tok in ln)
                        if ok: hits.append((f,i,k,tok))
                for tok in req:
                    ok = (tok.lower() in low) if is_ascii(tok) else (tok in ln)
                    if ok: req_hit=True
            if ME in ln: inb=False
    print(f"NSUX235_SCANNED_LINES={sc}")
    if hits:
        for h in hits[:200]: print(*h)
        print("FAIL"); return 1
    if sc>0 and not req_hit:
        print("FAIL: missing disclosure"); return 1
    print("PASS"); return 0
if __name__=="__main__": sys.exit(main())
