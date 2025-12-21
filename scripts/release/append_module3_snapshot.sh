#!/usr/bin/env bash
set -euo pipefail

FILE="docs/module_maps/module3_orchestrator_reconciliation_v1.md"

if [[ ! -f "$FILE" ]]; then
  echo "FAIL: target file not found: $FILE"
  exit 1
fi

# repo must be clean except the target file
if git status --porcelain | grep -v "docs/module_maps/module3_orchestrator_reconciliation_v1.md" | grep -q .; then
  echo "FAIL: repo not clean; commit or restore first"
  exit 1
fi

TS="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

python - <<'PY'
from __future__ import annotations
import subprocess
from pathlib import Path

def run(argv:list[str]) -> str:
    p = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return p.stdout.rstrip()

ts = "'" + "'"
file = Path("docs/module_maps/module3_orchestrator_reconciliation_v1.md")
t = file.read_text(encoding="utf-8").rstrip()

block = []
block.append("")
block.append(f"## 2A) Evidence Snapshot: tags (run {ts})")
block.append("")
block.append("```text")
block.append(run(["git","tag","--list","NS-RAG-*"]))
block.append(run(["git","tag","--list","NS-WF-*"]))
block.append(run(["git","tag","--list","NS-SE-*"]))
block.append("```")

block.append("")
block.append(f"## 2B) Evidence Snapshot: recent commits (run {ts})")
block.append("")
block.append("```text")
log = run(["git","--no-pager","log","--oneline","--decorate","-n","400"])
try:
    rg = subprocess.run(
        ["rg","-n",r"NS-RAG-|NS-WF-|NS-SE-|Orchestrator|orchestrator|AuthorSceneRequest|ASR|Query Planner|Material Grouping|Trace|Explain"],
        input=log,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    ).stdout.rstrip()
    block.append(rg)
except FileNotFoundError:
    block.append(log)
block.append("```")

block.append("")
block.append(f"## 2C) Evidence Snapshot: available guard scripts (run {ts})")
block.append("")
block.append("```text")
def find(prefix):
    try:
        out = run(["find","scripts/guards","-maxdepth","1","-type","f","-name",f"{prefix}*"])
        return "\n".join(sorted([l for l in out.splitlines() if l.strip()]))
    except Exception as e:
        return f"(find failed: {e})"

block.append(find("ns_rag_"))
block.append(find("ns_wf_"))
block.append(find("ns_se_"))
block.append("```")
block.append("")

file.write_text(t + "\n" + "\n".join(block), encoding="utf-8")
print("OK: appended Module 3 repo evidence snapshot")
PY
