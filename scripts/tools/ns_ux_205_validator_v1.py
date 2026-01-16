#!/usr/bin/env python3
from __future__ import annotations
import re, sys
from pathlib import Path

SSOT = Path("openspec/validators/ns_ux_205_validator_v1.md")
SCAN_DIRS = [
    Path("frontend/components/writingdesk"),
    Path("frontend/services/writingdesk"),
    Path("frontend/components/chat"),
    Path("frontend/services/chat"),
    Path("backend/app/services"),
    Path("artifacts/evidence"),
]
MARKER_LINE = "NSUX205:"
MARKER_BEGIN = "NSUX205-BEGIN"
MARKER_END = "NSUX205-END"


def parse(text: str):
    rules = {}
    cur = None
    for ln in text.splitlines():
        m = re.match(r"^##\s*(V-205-\d{2})\b", ln.strip())
        if m:
            cur = m.group(1)
            rules[cur] = []
            continue
        bm = re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if bm and cur:
            t = bm.group(1).strip()
            if t:
                rules[cur].append(t)
    for k, v in rules.items():
        if not v:
            raise SystemExit(f"FAIL: empty token list {k}")
    return rules


def is_ascii(s: str) -> bool:
    try:
        s.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False


def iter_files():
    out = []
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
    forbidden = [r for r in rules if r != "V-205-10"]
    required = rules["V-205-10"]

    scanned = 0
    hits = []
    req_hit = False
    in_block = False
    for f in iter_files():
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, ln in enumerate(lines, start=1):
            if MARKER_BEGIN in ln:
                in_block = True
            marked = (MARKER_LINE in ln) or in_block
            if marked:
                scanned += 1
                low = ln.lower()
                for rid in forbidden:
                    for t in rules[rid]:
                        if is_ascii(t):
                            if t.lower() in low:
                                hits.append((f, i, rid, t))
                        else:
                            if t in ln:
                                hits.append((f, i, rid, t))
                for t in required:
                    if (t.lower() in low) if is_ascii(t) else (t in ln):
                        req_hit = True
            if MARKER_END in ln:
                in_block = False

    print(f"SSOT_VALIDATOR={SSOT}")
    print(f"NSUX205_SCANNED_LINES={scanned}")
    if hits:
        print("HITS:")
        for f, i, rid, t in hits[:200]:
            print(f"{f}:{i}: {rid}: {t}")
        print("FAIL")
        return 1
    if scanned > 0 and not req_hit:
        print("FAIL: missing disclosure (V-205-10)")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
