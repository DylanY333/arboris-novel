#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-GIT-WRITE-IMPL-002"

policy="FAIL"
exit_code=1

output="$(bash scripts/tools/mswea_git_write_fix_pack_v1.sh)"

fail() {
  echo "${output}"
  exit 1
}

rg -n "FIX_PACK=mswea_git_write_fix_pack_v1" <<<"${output}" >/dev/null || fail
rg -n "sudo chown -R" <<<"${output}" >/dev/null || fail
rg -n "sudo chmod -R" <<<"${output}" >/dev/null || fail
rg -n "sudo chflags -R" <<<"${output}" >/dev/null || fail
rg -n "touch \.git/index.lock" <<<"${output}" >/dev/null || fail
rg -n "touch \.git/ORIG_HEAD.lock" <<<"${output}" >/dev/null || fail
rg -n "git add -n" <<<"${output}" >/dev/null || fail

policy="PASS"
exit_code=0

echo "POLICY_MSWEA_GIT_WRITE_IMPL_002=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
