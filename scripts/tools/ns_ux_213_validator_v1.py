#!/usr/bin/env python3
from __future__ import annotations
import re, sys
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, List

SSOT = Path("openspec/validators/ns_ux_213_validator_v1.md")
SCAN_DIRS = [
    Path("frontend/components/writingdesk"),
    Path("frontend/services/writingdesk"),
    Path("frontend/components/chat"),
    Path("frontend/services/chat"),
    Path("backend/app/services"),
    Path("artifacts/evidence"),
]
MARKER_LINE = "NSUX213:"
MARKER_BEGIN = "NSUX213-BEGIN"
MARKER_END = "NSUX213-END"
RULES = ["V-213-01", "V-213-02"]
REQ = "V-213-02"

@dataclass(frozen=True)
class Hit:
    path: str
    line: int
    rid: str
    tok: str


def is_ascii(s: str) -> bool:
    try:
        s.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False


def parse(txt: str) -> Dict[str, List[str]]:
    rules: Dict[str, List[str]] = {rid: [] for rid in RULES}
    cur = None
    for ln in txt.splitlines():
        m = re.match(r"^##\s*(V-213-\d{2})\b", ln.strip())
        if m:
            cur = m.group(1)
            continue
        bm = re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if bm and cur in rules:
            t = bm.group(1).strip()
            if t:
                rules[cur].append(t)
    for rid in RULES:
        if not rules[rid]:
            raise SystemExit(f"FAIL: empty token list {rid}")
    return rules


def iter_files() -> List[Path]:
    out: List[Path] = []
    for d in SCAN_DIRS:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file():
                out.append(p)
    return out


def main() -> int:
    if not SSOT.exists():
        print(f"FAIL: missing SSOT {SSOT}", file=sys.stderr)
        return 1
    rules = parse(SSOT.read_text(encoding="utf-8", errors="replace"))
    scanned = 0
    hits: List[Hit] = []
    req_hit = False
    in_block = False
    for f in iter_files():
        for i, ln in enumerate(
            f.read_text(encoding="utf-8", errors="replace").splitlines(), start=1
        ):
            if MARKER_BEGIN in ln:
                in_block = True
            marked = (MARKER_LINE in ln) or in_block
            if marked:
                scanned += 1
                low = ln.lower()
                for rid, toks in rules.items():
                    for tok in toks:
                        ok = (tok.lower() in low) if is_ascii(tok) else (tok in ln)
                        if ok:
                            hits.append(Hit(str(f), i, rid, tok))
                            if rid == REQ:
                                req_hit = True
            if MARKER_END in ln:
                in_block = False

    print(f"SSOT_VALIDATOR={SSOT}")
    print(f"NSUX213_SCANNED_LINES={scanned}")
    if hits:
        print("HITS:")
        for h in hits[:200]:
            print(f"{h.path}:{h.line}: {h.rid}: {h.tok}")
    if any(h.rid != REQ for h in hits):
        print("FAIL")
        return 1
    if scanned > 0 and not req_hit:
        print("FAIL: missing explicit advice consent token")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
