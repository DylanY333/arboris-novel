from __future__ import annotations
import re, sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

SSOT = Path("openspec/validators/ns_ux_221_validator_v1.md")
SCAN_DIRS = [
    Path("frontend/components/writingdesk"),
    Path("frontend/services/writingdesk"),
    Path("frontend/components/chat"),
    Path("frontend/services/chat"),
    Path("backend/app/services"),
    Path("artifacts/evidence"),
]
MARKER_LINE="NSUX221:"
MARKER_BEGIN="NSUX221-BEGIN"
MARKER_END="NSUX221-END"
RULES=[f"V-221-{i:02d}" for i in range(1,11)]
REQ="V-221-10"

@dataclass(frozen=True)
class Hit:
    path:str; line_no:int; rule_id:str; token:str

def is_ascii(s:str)->bool:
    try: s.encode("ascii"); return True
    except: return False

def parse_ssot(txt:str)->Dict[str,List[str]]:
    tokens={k:[] for k in RULES}
    cur=None
    hdr=re.compile(r"^\s*###\s*(V-221-\d{2})\b")
    for ln in txt.splitlines():
        m=hdr.match(ln)
        if m:
            cur=m.group(1); continue
        bm=re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if bm and cur in tokens:
            t=bm.group(1).strip().strip("`")
            if t: tokens[cur].append(t)
    for k,v in tokens.items():
        if not v: raise SystemExit(f"FAIL: empty token list {k}")
    # de-dup
    for k in RULES:
        seen=set(); out=[]
        for t in tokens[k]:
            if t not in seen:
                seen.add(t); out.append(t)
        tokens[k]=out
    return tokens

def iter_files():
    out=[]
    for d in SCAN_DIRS:
        if not d.exists(): continue
        for p in d.rglob("*"):
            if p.is_file() and p.suffix.lower() not in {".png",".jpg",".jpeg",".gif",".pdf",".zip"}:
                out.append(p)
    return out

def main()->int:
    if not SSOT.exists():
        print(f"FAIL: missing SSOT {SSOT}", file=sys.stderr); return 1
    tokens=parse_ssot(SSOT.read_text(encoding="utf-8", errors="replace"))
    forbidden=[r for r in RULES if r!=REQ]
    required=tokens[REQ]

    scanned=0
    hits:List[Hit]=[]
    req_hit=False
    in_block=False

    for f in iter_files():
        lines=f.read_text(encoding="utf-8", errors="replace").splitlines()
        for i,ln in enumerate(lines, start=1):
            if MARKER_BEGIN in ln: in_block=True
            marked=(MARKER_LINE in ln) or in_block
            if marked:
                scanned += 1
                low=ln.lower()
                for rid in forbidden:
                    for tok in tokens[rid]:
                        ok=(tok.lower() in low) if is_ascii(tok) else (tok in ln)
                        if ok: hits.append(Hit(str(f), i, rid, tok))
                for tok in required:
                    ok=(tok.lower() in low) if is_ascii(tok) else (tok in ln)
                    if ok: req_hit=True
            if MARKER_END in ln: in_block=False

    print(f"SSOT_VALIDATOR={SSOT}")
    print(f"NSUX221_SCANNED_LINES={scanned}")
    for rid in RULES: print(f"{rid}_keywords={len(tokens[rid])}")
    counts={rid:0 for rid in RULES}
    for h in hits: counts[h.rule_id]+=1
    for rid in RULES: print(f"{rid}_count={counts[rid]}")
    if hits:
        print("HITS:")
        hits.sort(key=lambda h:(h.path,h.line_no,h.rule_id,h.token))
        for h in hits[:200]:
            print(f"{h.path}:{h.line_no}: {h.rule_id}: {h.token}")
        print("FAIL"); return 1
    if scanned>0 and not req_hit:
        print("FAIL: missing V-221-10 required structure token"); return 1
    print("PASS"); return 0

if __name__=="__main__":
    raise SystemExit(main())
