#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
source "${ROOT}/scripts/tools/ns_path_roots_v1.sh"
TOOLCHAIN_HELPER="${ROOT}/scripts/tools/ns_toolchain_bins_v1.sh"
PLIST_SRC="${ROOT}/scripts/tools/launchd/w3_loop_daemon_launchagent_v1.plist"
PLIST_DST="${HOME}/Library/LaunchAgents/mswea.w3.loop.daemon.v1.plist"
LOG_DIR="${PROJECT_ROOT}/artifacts/w3_loop"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

mkdir -p "${LOG_DIR}"
[[ -f "${PLIST_SRC}" ]] || fail "missing_plist"
[[ -f "${TOOLCHAIN_HELPER}" ]] || { echo "RESULT=FAIL reason=toolchain_helper_missing"; exit 2; }

set +e
source "${TOOLCHAIN_HELPER}"
rc=$?
set -e
if [[ $rc -ne 0 ]]; then
  echo "RESULT=FAIL reason=toolchain_helper_missing"
  exit 2
fi

sed -e "s#__PROJECT_ROOT__#${PROJECT_ROOT}#g" \
    -e "s#__GIT_BIN__#${GIT_BIN}#g" \
    -e "s#__PYTHON_BIN__#${PYTHON_BIN}#g" \
    "${PLIST_SRC}" > "${PLIST_DST}"

launchctl bootout "gui/$(id -u)" "${PLIST_DST}" >/dev/null 2>&1 || true
launchctl bootstrap "gui/$(id -u)" "${PLIST_DST}"
launchctl kickstart -k "gui/$(id -u)/mswea.w3.loop.daemon.v1"

echo "RESULT=PASS"
