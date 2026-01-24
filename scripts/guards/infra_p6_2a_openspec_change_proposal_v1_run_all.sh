#!/usr/bin/env bash
set -euo pipefail

echo "START"

repo_root="$(git rev-parse --show-toplevel)"
cd "${repo_root}"

allowed_paths=(
  "openspec/changes/p6_2a_batch_executor_governance_v1/CHANGELOG.md"
  "openspec/changes/p6_2a_batch_executor_governance_v1/proposal.md"
  "scripts/guards/infra_p6_2a_openspec_change_proposal_v1_run_all.sh"
)

allowed_prefixes=(
  "openspec/changes/p6_2a_batch_executor_governance_v1/"
)

status="$(git status --porcelain)"
if [[ -n "${status}" ]]; then
  while IFS= read -r line; do
    [[ -z "${line}" ]] && continue
    path="${line:3}"
    allowed="no"
    for allowed_path in "${allowed_paths[@]}"; do
      if [[ "${path}" == "${allowed_path}" ]]; then
        allowed="yes"
        break
      fi
    done
    if [[ "${allowed}" != "yes" ]]; then
      for allowed_prefix in "${allowed_prefixes[@]}"; do
        if [[ "${path}" == "${allowed_prefix}"* ]]; then
          allowed="yes"
          break
        fi
      done
    fi
    if [[ "${allowed}" != "yes" ]]; then
      echo "RESULT=FAIL reason=dirty_workspace:${path}"
      exit 1
    fi
  done <<< "${status}"
fi

if ! reason="$(python3 - <<'PY'
from pathlib import Path

proposal_path = Path("openspec/changes/p6_2a_batch_executor_governance_v1/proposal.md")
changelog_path = Path("openspec/changes/p6_2a_batch_executor_governance_v1/CHANGELOG.md")

if not proposal_path.exists():
    print("proposal_missing")
    raise SystemExit(1)
if not changelog_path.exists():
    print("changelog_missing")
    raise SystemExit(1)

required_sections = [
    "Intent",
    "Non-Goals",
    "Canonical Interfaces (SSOT)",
    "Security & Role Split",
    "Close-loop Requirements",
    "Failure Semantics",
    "Compatibility",
    "Acceptance Criteria",
]

text = proposal_path.read_text(encoding="utf-8")
sections = {}
current = None
buffer = []
for line in text.splitlines():
    if line.startswith("## "):
        if current is not None:
            sections[current] = "\n".join(buffer).strip()
        current = line[3:].strip()
        buffer = []
    else:
        if current is not None:
            buffer.append(line)
if current is not None:
    sections[current] = "\n".join(buffer).strip()

missing = [name for name in required_sections if name not in sections]
if missing:
    print("proposal_missing_sections:" + ",".join(missing))
    raise SystemExit(1)

for name in required_sections:
    content = sections.get(name, "")
    if "MUST" not in content and "SHOULD" not in content:
        print("proposal_missing_modal:" + name)
        raise SystemExit(1)

changelog = changelog_path.read_text(encoding="utf-8")
for token in ("Proposal created", "Scope", "Version"):
    if token not in changelog:
        print("changelog_missing:" + token)
        raise SystemExit(1)

print("OK")
PY
)"; then
  echo "RESULT=FAIL reason=${reason}"
  exit 1
fi

echo "RESULT=PASS"
exit 0
