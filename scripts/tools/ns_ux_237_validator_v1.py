#!/usr/bin/env python3
from __future__ import annotations
import re, sys
from pathlib import Path

SSOT=Path("openspec/validators/ns_ux_237_validator_v1.md")
SCAN=[Path("frontend/components/writingdesk"),Path("frontend/services/writingdesk"),
      Path("frontend/components/chat"),Path("frontend/services/chat"),
      Path("backend/app/services"),Path("artifacts/evidence")]
ML,MB,ME="NSUX237:","NSUX237-BEGIN","NSUX237-END"
RULES=[f"V-237-{i:02d}" for i in range(1,11)]
REQ="V-237-10"
COND="V-237-09"
CUE="AUTHOR_REQUESTED_TERMINATION"

def parse(txt:str):
    r={};cur=None
    for ln in txt.splitlines():
        m=re.match(r"^##\s*(V-237-\d{2})\b", ln.strip())
        if m: cur=m.group(1); r[cur]=[]; continue
        b=re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if b and cur in r:
            t=b.group(1).strip().strip("`")
            if t: r[cur].append(t)
    for k in RULES:
        if k not in r or (k!=COND and not r[k]):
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
    r=parse(SSOT.read_text(encoding="utf-8", errors="replace"))
    forb=[k for k in RULES if k not in (REQ,COND)]
    req=r[REQ]
    cond_terms=r[COND]
    scanned=0; inb=False; hits=[]; req_hit=False
    cond_hit_without_cue=False
    for f in files():
        for i,ln in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(),1):
            if MB in ln: inb=True
            if (ML in ln) or inb:
                scanned+=1; low=ln.lower()
                for k in forb:
                    for tok in r[k]:
                        ok=(tok.lower() in low) if is_ascii(tok) else (tok in ln)
                        if ok: hits.append((f,i,k,tok))
                cond_found=False
                for tok in cond_terms:
                    if tok.startswith("#") or tok.strip()=="":
                        continue
                    ok=(tok.lower() in low) if is_ascii(tok) else (tok in ln)
                    if ok: cond_found=True
                if cond_found and (CUE.lower() not in low):
                    cond_hit_without_cue=True
                for tok in req:
                    ok=(tok.lower() in low) if is_ascii(tok) else (tok in ln)
                    if ok: req_hit=True
            if ME in ln: inb=False

    print(f"SSOT_VALIDATOR={SSOT}")
    print(f"NSUX237_SCANNED_LINES={scanned}")
    if hits:
        print("HITS:")
        for f,i,k,tok in hits[:200]:
            print(f"{f}:{i}: {k}: {tok}")
        print("FAIL"); return 1
    if cond_hit_without_cue:
        print("FAIL: termination language without AUTHOR_REQUESTED_TERMINATION cue"); return 1
    if scanned>0 and not req_hit:
        print("FAIL: missing disclosure (V-237-10)"); return 1
    print("PASS"); return 0

if __name__=="__main__": sys.exit(main())
