from __future__ import annotations
import re, sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

SSOT = Path("openspec/validators/ns_ux_233_validator_v1.md")
SCAN = [
    Path("frontend/components/writingdesk"),
    Path("frontend/services/writingdesk"),
    Path("frontend/components/chat"),
    Path("frontend/services/chat"),
    Path("backend/app/services"),
    Path("artifacts/evidence"),
]
MARK = "NSUX233:"
BEGIN = "NSUX233-BEGIN"
END = "NSUX233-END"
RULES = [f"V-233-{i:02d}" for i in range(1, 11)]
REQ = "V-233-10"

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

def parse(txt: str) -> Dict[str, List[str]]:
    rules: Dict[str, List[str]] = {k: [] for k in RULES}
    cur = None

    def scan(hdr_re: re.Pattern) -> None:
        nonlocal cur
        for ln in txt.splitlines():
            m = hdr_re.match(ln)
            if m:
                cur = m.group(1)
                continue
            bm = re.match(r"^\s*-\s*(.+?)\s*$", ln)
            if bm and cur in rules:
                t = bm.group(1).strip().strip("`")
                if t:
                    rules[cur].append(t)

    # primary: ### headings (preferred)
    scan(re.compile(r"^\s*###\s*(V-233-\d{2})\b"))
    # fallback: ## headings (if used)
    if any(not rules[k] for k in rules):
        scan(re.compile(r"^\s*##\s*(V-233-\d{2})\b"))

    for k, v in rules.items():
        if not v:
            raise SystemExit(f"FAIL: empty token list {k}")
    for k in RULES:
        seen = set()
        out: List[str] = []
        for t in rules[k]:
            if t not in seen:
                seen.add(t)
                out.append(t)
        rules[k] = out
    return rules

def iter_files():
    out = []
    for d in SCAN:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file() and p.suffix.lower() not in {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip"}:
                out.append(p)
    return out

def main() -> int:
    if not SSOT.exists():
        print(f"FAIL: SSOT not found: {SSOT}", file=sys.stderr)
        return 1
    rules = parse(SSOT.read_text(encoding="utf-8", errors="replace"))
    forb = [r for r in RULES if r != REQ]
    scanned = 0
    hits: List[Hit] = []
    req_hit = False
    in_block = False
    for f in iter_files():
        for i, ln in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if BEGIN in ln:
                in_block = True
            marked = (MARK in ln) or in_block
            if marked:
                scanned += 1
                low = ln.lower()
                for rid in forb:
                    for tok in rules[rid]:
                        ok = (tok.lower() in low) if is_ascii(tok) else (tok in ln)
                        if ok:
                            hits.append(Hit(str(f), i, rid, tok))
                for tok in rules[REQ]:
                    ok = (tok.lower() in low) if is_ascii(tok) else (tok in ln)
                    if ok:
                        req_hit = True
            if END in ln:
                in_block = False

    print(f"SSOT_VALIDATOR={SSOT}")
    print(f"NSUX233_SCANNED_LINES={scanned}")
    if hits:
        print("HITS:")
        hits.sort(key=lambda h: (h.path, h.line_no, h.rule_id, h.token))
        for h in hits[:200]:
            print(f"{h.path}:{h.line_no}: {h.rule_id}: {h.token}")
        print("FAIL")
        return 1
    if scanned > 0 and not req_hit:
        print("FAIL: missing V-233-10 required token")
        return 1
    print("PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
