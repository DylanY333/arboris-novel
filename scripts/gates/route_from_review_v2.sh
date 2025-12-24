#!/usr/bin/env bash
set -euo pipefail

# Router v2: always exit=0. Never "fails"; it only routes.
# Input: either stdin (review text) or no args (UNCLASSIFIED).
# Output: 4 lines, machine-parseable.

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

txt="$(cat 2>/dev/null || true)"

if [[ -z "${txt}" ]]; then
  echo "gate=UNCLASSIFIED"
  echo "owner=Human+Architect"
  echo "next=Provide reviewer text to router stdin"
  echo "task_type=Unknown"
  exit 0
fi

# Very small deterministic routing (extend later via SSOT if needed)
# Priority: GX first (environment/tooling), then G0..G5 hints.
if echo "$txt" | rg -n --pcre2 'index\.lock|Operation not permitted|permission denied' >/dev/null 2>&1; then
  echo "gate=GX-01"
  echo "owner=Human(Environment)"
  echo "next=Fix .git permissions/locks; rerun"
  echo "task_type=EnvFix"
  exit 0
fi

if echo "$txt" | rg -n --pcre2 'command not found|rg:|python:|pytest:' >/dev/null 2>&1; then
  echo "gate=GX-03"
  echo "owner=Human(Environment)"
  echo "next=Install/make tools available (rg/python/pytest); rerun"
  echo "task_type=ToolingMissing"
  exit 0
fi

if echo "$txt" | rg -n --pcre2 'Spec Silence|SSOT Conflict|Architect Spec Delta Required|missing SSOT' >/dev/null 2>&1; then
  echo "gate=G2"
  echo "owner=Architect"
  echo "next=Create Spec Delta / freeze deps; rerun"
  echo "task_type=SpecDelta"
  exit 0
fi

if echo "$txt" | rg -n --pcre2 'Scope Violation|Files Outside TaskCard|workspace not clean' >/dev/null 2>&1; then
  echo "gate=G0"
  echo "owner=Builder"
  echo "next=Clean workspace/scope; rerun evidence"
  echo "task_type=WorkspaceScope"
  exit 0
fi

if echo "$txt" | rg -n --pcre2 'Evidence Missing|Script Required|Missing Validation|Missing Router Output' >/dev/null 2>&1; then
  echo "gate=G3"
  echo "owner=Builder"
  echo "next=Use evidence_reply_pack + include router output; rerun"
  echo "task_type=Evidence"
  exit 0
fi

echo "gate=UNCLASSIFIED"
echo "owner=Human+Architect"
echo "next=Input not recognized; attach full reviewer stdout"
echo "task_type=Unknown"
exit 0
