#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
source "${ROOT}/scripts/tools/ns_path_roots_v1.sh"
TOOLCHAIN_HELPER="${ROOT}/scripts/tools/ns_toolchain_bins_v1.sh"
PLIST_SRC="${ROOT}/scripts/tools/launchd/w3_alert_summary_launchagent_v1.plist"
PLIST_DST="${HOME}/Library/LaunchAgents/mswea.w3.alert.summary.v1.plist"
LOG_DIR="${PROJECT_ROOT}/artifacts/w3_alerts/summary"

mkdir -p "${LOG_DIR}"
[[ -f "${PLIST_SRC}" ]] || { echo "RESULT=FAIL reason=missing_plist"; exit 1; }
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
launchctl kickstart -k "gui/$(id -u)/mswea.w3.alert.summary.v1"

echo "RESULT=PASS"
