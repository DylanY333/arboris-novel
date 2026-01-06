#!/usr/bin/env python3
from __future__ import annotations
import re
import sys
from pathlib import Path

def main() -> int:
    if len(sys.argv) != 3:
        print("usage: p4_policy_pack_normalize_v1.py <in> <out>", file=sys.stderr)
        return 2
    inp = Path(sys.argv[1])
    outp = Path(sys.argv[2])
    if not inp.exists():
        print(f"FAIL: missing input: {inp}", file=sys.stderr)
        return 1

    lines = inp.read_text(encoding="utf-8", errors="replace").splitlines()

    policy_re = re.compile(r"^POLICY_NSUX(\d+)=([A-Z_]+)$")
    exit_re = re.compile(r"^exit=\d+$")

    seen = set()
    policies = []
    exit_line = ""

    for ln in lines:
        m = policy_re.match(ln.strip())
        if m:
            key = (m.group(1), m.group(2))
            if key not in seen:
                seen.add(key)
                policies.append((int(m.group(1)), ln.strip()))
        if exit_re.match(ln.strip()):
            exit_line = ln.strip()

    policies.sort(key=lambda x: x[0])
    out_lines = [p[1] for p in policies]
    if exit_line:
        out_lines.append(exit_line)

    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text("\n".join(out_lines) + ("\n" if out_lines else ""), encoding="utf-8")
    print(f"OK: wrote {outp}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
