from __future__ import annotations
import re, sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

SSOT = Path("openspec/validators/ns_ux_217_validator_v1.md")
SCAN_DIRS = [Path("frontend/components/writingdesk"),Path("frontend/services/writingdesk"),
             Path("frontend/components/chat"),Path("frontend/services/chat"),
             Path("backend/app/services"),Path("artifacts/evidence")]
MARKER_LINE="NSUX217:"; MARKER_BEGIN="NSUX217-BEGIN"; MARKER_END="NSUX217-END"
RULE_IDS=[f"V-217-{i:02d}" for i in range(1,11)]
REQUIRED="V-217-10"

@dataclass(frozen=True)
class Hit: path:str; line_no:int; rule_id:str; token:str

def is_ascii(s:str)->bool:
    try: s.encode("ascii"); return True
    except: return False

def parse_ssot(text:str)->Dict[str,List[str]]:
    tokens={rid:[] for rid in RULE_IDS}
    hdr=re.compile(r"^\s*###\s*(V-217-\d{2})\b")
    cur=None
    for ln in text.splitlines():
        m=hdr.match(ln)
        if m: cur=m.group(1); continue
        bm=re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if bm and cur in tokens:
            t=bm.group(1).strip().strip("`")
            if t: tokens[cur].append(t)
    for rid in RULE_IDS:
        if not tokens[rid]: raise SystemExit(f"FAIL: empty token list {rid}")
    for rid in RULE_IDS:
        seen=set(); out=[]
        for t in tokens[rid]:
            if t not in seen: seen.add(t); out.append(t)
        tokens[rid]=out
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
        print(f"FAIL: SSOT not found: {SSOT}", file=sys.stderr); return 1
    rules=parse_ssot(SSOT.read_text(encoding="utf-8", errors="replace"))
    forb=[r for r in RULE_IDS if r!=REQUIRED]
    scanned=0; hits=[]; req_hit=False; in_block=False
    counts={rid:0 for rid in RULE_IDS}
    for f in iter_files():
        for i,ln in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(),1):
            if MARKER_BEGIN in ln: in_block=True
            marked=(MARKER_LINE in ln) or in_block
            if marked:
                scanned+=1; low=ln.lower()
                for rid in forb:
                    for tok in rules[rid]:
                        ok = (tok.lower() in low) if is_ascii(tok) else (tok in ln)
                        if ok:
                            hits.append((f,i,rid,tok)); counts[rid]+=1
                for tok in rules[REQUIRED]:
                    ok = (tok.lower() in low) if is_ascii(tok) else (tok in ln)
                    if ok: req_hit=True
            if MARKER_END in ln: in_block=False

    print(f"SSOT_VALIDATOR={SSOT}")
    print(f"NSUX217_SCANNED_LINES={scanned}")
    for rid in RULE_IDS: print(f"{rid}_keywords={len(rules[rid])}")
    for rid in RULE_IDS: print(f"{rid}_count={counts[rid]}")
    if hits:
        print("HITS:")
        for f,i,rid,tok in hits[:200]:
            print(f"{f}:{i}: {rid}: {tok}")
        print("FAIL"); return 1
    if scanned>0 and not req_hit:
        print("FAIL: missing V-217-10 required token"); return 1
    print("PASS"); return 0

if __name__=="__main__":
    raise SystemExit(main())
