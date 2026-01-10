#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-021-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_agent_inbox_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"

  output="$(python3 scripts/tools/mswea_agent_inbox_enqueue_v1.py \
    --factory-root "${tmp_factory}" \
    --task-id "FACTORY-021" \
    --source "codex" \
    --payload-text "descriptor payload")"

  if printf '%s' "${output}" | rg -n "INBOX_VERSION=v1|ENQUEUED_ID=|TASK_ID=FACTORY-021|PAYLOAD_HASH=" >/dev/null; then
    list_out="$(python3 scripts/tools/mswea_agent_inbox_list_v1.py --factory-root "${tmp_factory}")"
    if printf '%s' "${list_out}" | rg -n "INBOX_JOBS_FOUND=1" >/dev/null; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_FACTORY_021=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
