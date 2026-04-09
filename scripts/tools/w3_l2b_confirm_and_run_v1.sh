#!/usr/bin/env bash
# W3 L2B confirm executor: prompt human, run codex in worktree, export patch.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
L2B_ROOT="${ROOT}/artifacts/w3_l2b"
AUTO_CODE_CONFIRM_POLICY="${AUTO_CODE_CONFIRM_POLICY:-off}"
AUTO_CODE_CONFIRM_ALLOWLIST="${AUTO_CODE_CONFIRM_ALLOWLIST:-}"
CODEX_BIN="${CODEX_BIN:-${CODEX_CLI_BIN:-}}"
ENV_HELPER="${ROOT}/scripts/tools/ns_codex_runtime_env_v1.sh"
W3_TARGET_TASK_ID="${W3_TARGET_TASK_ID:-}"
W3_TARGET_L2B_DIR="${W3_TARGET_L2B_DIR:-}"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -f "${ENV_HELPER}" ]]; then
  # shellcheck disable=SC1090
  source "${ENV_HELPER}" || true
fi

if [[ -z "${CODEX_BIN}" ]]; then
  if [[ -x "/Users/dylanyeh/.nvm/versions/node/v22.16.0/bin/codex" ]]; then
    CODEX_BIN="/Users/dylanyeh/.nvm/versions/node/v22.16.0/bin/codex"
  elif [[ -x "${HOME}/bin/codex-nvm" ]]; then
    CODEX_BIN="${HOME}/bin/codex-nvm"
  fi
fi

if [[ -z "${CODEX_BIN}" || ! -x "${CODEX_BIN}" ]]; then
  fail "codex_bin_missing"
fi
case "${CODEX_BIN}" in
  */bin/codex|*/bin/codex-nvm) ;;
  *)
    fail "codex_bin_not_allowed"
    ;;
esac

if [[ ! -d "${L2B_ROOT}" ]]; then
  echo "L2B_FOUND=0"
  echo "L2B_CONFIRMED=0"
  echo "CODEX_RUNS=0"
  echo "PATCHES_GENERATED=0"
  echo "NO_APPLY=true"
  echo "RESULT=PASS"
  exit 0
fi

L2B_FOUND=0
L2B_CONFIRMED=0
CODEX_RUNS=0
PATCHES_GENERATED=0
CODEX_RAN="false"
CODEX_EXIT="0"

allowlist_has() {
  local needle="$1"
  local list="${AUTO_CODE_CONFIRM_ALLOWLIST}"
  if [[ -z "${needle}" || -z "${list}" ]]; then
    return 1
  fi
  list="${list//,/ }"
  for item in ${list}; do
    if [[ "${item}" == "${needle}" ]]; then
      return 0
    fi
  done
  return 1
}

confirm_exec() {
  local answer
  if [[ -n "${CONFIRM_EXECUTION:-}" ]]; then
    answer="${CONFIRM_EXECUTION}"
  else
    printf "CONFIRM_EXECUTION=yes/no: "
    read -r answer
  fi
  if [[ "${answer}" == "yes" ]]; then
    return 0
  fi
  return 1
}

select_latest_dir() {
  local task_id="$1"
  local base="${L2B_ROOT}/${task_id}"
  if [[ ! -d "${base}" ]]; then
    return 1
  fi
  local latest
  latest="$(ls -1 "${base}" 2>/dev/null | sort | tail -n 1 || true)"
  if [[ -z "${latest}" ]]; then
    return 1
  fi
  echo "${base}/${latest}"
}

iter_dirs=()
if [[ -n "${W3_TARGET_TASK_ID}" ]]; then
  if [[ -n "${W3_TARGET_L2B_DIR}" ]]; then
    iter_dirs=("${W3_TARGET_L2B_DIR}")
  else
    latest_dir="$(select_latest_dir "${W3_TARGET_TASK_ID}" || true)"
    if [[ -n "${latest_dir}" ]]; then
      iter_dirs=("${latest_dir}")
    fi
  fi
else
  for path in "${L2B_ROOT}"/*/*; do
    iter_dirs+=("${path}")
  done
fi

for task_dir in "${iter_dirs[@]}"; do
  [[ -d "${task_dir}" ]] || continue
  L2B_FOUND=$((L2B_FOUND + 1))

  prompt="${task_dir}/prompt.txt"
  repo="${task_dir}/repo"
  meta="${task_dir}/meta.json"

  if [[ ! -s "${prompt}" || ! -d "${repo}" || ! -s "${meta}" ]]; then
    continue
  fi

  task_id="$(python3 - <<'PY' "${meta}"
import json,sys
data=json.load(open(sys.argv[1]))
print(data.get("task_id","unknown"))
PY
)"

  echo "TASK_ID=${task_id}"
  echo "ROUTE=L2B"
  echo "WORKTREE=${repo}"
  echo "PROMPT=${prompt}"

  if [[ -n "${W3_TARGET_TASK_ID}" && "${task_id}" != "${W3_TARGET_TASK_ID}" ]]; then
    echo "SKIP_TASK=${task_id}"
    continue
  fi

  if [[ "${AUTO_CODE_CONFIRM_POLICY}" == "allowlist" ]]; then
    if ! allowlist_has "${task_id}"; then
      echo "SKIP_TASK=${task_id}"
      continue
    fi
  fi

  if ! confirm_exec; then
    echo "SKIP_TASK=${task_id}"
    continue
  fi

  if [[ -z "${CODEX_HOME:-}" ]]; then
    CODEX_HOME="/Users/dylanyeh/.cache/mswea/codex_home_auth"
  fi
  mkdir -p "${CODEX_HOME}/sessions"
  chmod -R u+rwX "${CODEX_HOME}"
  echo "CODEX_HOME_EFFECTIVE=${CODEX_HOME}"
  echo "CODEX_SESSIONS_DIR=${CODEX_HOME}/sessions"

  L2B_CONFIRMED=$((L2B_CONFIRMED + 1))

  CODEX_RAN="true"
  CODEX_EXIT=0
  codex_stdout="${task_dir}/codex.stdout.txt"
  codex_stderr="${task_dir}/codex.stderr.txt"
  codex_last="${task_dir}/codex.last_message.txt"
  codex_invocation="${task_dir}/codex.invocation.txt"
  touch "${codex_stdout}" "${codex_stderr}"
  echo "CODEX_STDOUT_PATH=${codex_stdout}"
  echo "CODEX_STDERR_PATH=${codex_stderr}"
  {
    echo "DATE_UTC=$(date -u +%Y%m%dT%H%M%SZ)"
    echo "WORKDIR=${repo}"
    echo "CODEX_BIN=${CODEX_BIN}"
    echo "CODEX_HOME=${CODEX_HOME:-}"
    if [[ -n "${CODEX_API_KEY:-}" ]]; then
      echo "CODEX_API_KEY_PRESENT=true"
    else
      echo "CODEX_API_KEY_PRESENT=false"
    fi
    echo "HTTP_PROXY=${HTTP_PROXY:-}"
    echo "HTTPS_PROXY=${HTTPS_PROXY:-}"
    echo "NO_PROXY=${NO_PROXY:-}"
    echo "PATH_HEAD=$(echo "${PATH}" | awk -F: '{print $1\":\"$2\":\"$3\":\"$4}')"
    echo "CMD=${CODEX_BIN} exec <prompt.txt>"
  } > "${codex_invocation}"
  touch "${codex_last}"
  echo "CODEX_EXIT=UNKNOWN" > "${codex_last}"
  echo "FALLBACK_USED=true" >> "${codex_last}"
  set +e
  (
    cd "${repo}"
    CODEX_API_KEY="${CODEX_API_KEY:-}" "${CODEX_BIN}" exec "$(cat "${prompt}")" \
      > "${codex_stdout}" \
      2> "${codex_stderr}"
  )
  CODEX_EXIT=$?
  set -e
  echo "${CODEX_EXIT}" > "${task_dir}/codex.exitcode.txt"
  {
    echo "CODEX_EXIT=${CODEX_EXIT}"
    echo "FALLBACK_USED=true"
    echo "STDOUT_BYTES=$(wc -c < "${codex_stdout}" | tr -d ' ')"
    echo "STDERR_BYTES=$(wc -c < "${codex_stderr}" | tr -d ' ')"
  } > "${codex_last}"
  if [[ -s "${codex_stderr}" || -s "${codex_stdout}" ]]; then
    cat "${codex_stderr}" "${codex_stdout}" >> "${codex_last}" 2>/dev/null || true
  fi
  CODEX_RUNS=$((CODEX_RUNS + 1))

  (
    cd "${repo}"
    git add -N .
    git diff
  ) > "${task_dir}/proposed.patch"

  if [[ -s "${task_dir}/proposed.patch" ]]; then
    PATCHES_GENERATED=$((PATCHES_GENERATED + 1))
  fi

  python3 - <<'PY' "${task_dir}/exec.meta.json" "${task_id}" "${CODEX_EXIT}"
import json,sys
from datetime import datetime, timezone
payload = {
  "task_id": sys.argv[2],
  "executor": "codex-cli",
  "confirmed_by_human": True,
  "executed_at": datetime.now(timezone.utc).isoformat(),
  "codex_exit": int(sys.argv[3]),
}
with open(sys.argv[1], "w", encoding="utf-8") as f:
  json.dump(payload, f, indent=2, sort_keys=True)
  f.write("\n")
PY
done

echo "L2B_FOUND=${L2B_FOUND}"
echo "L2B_CONFIRMED=${L2B_CONFIRMED}"
echo "CODEX_RUNS=${CODEX_RUNS}"
echo "CODEX_RAN=${CODEX_RAN}"
echo "CODEX_EXIT=${CODEX_EXIT}"
echo "PATCHES_GENERATED=${PATCHES_GENERATED}"
echo "NO_APPLY=true"
if [[ "${CODEX_RAN}" == "true" && "${CODEX_EXIT}" != "0" ]]; then
  echo "RESULT=FAIL reason=codex_exit_${CODEX_EXIT}"
  exit 1
fi
echo "RESULT=PASS"
