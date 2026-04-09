#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
source "${REPO_ROOT}/scripts/tools/ns_path_roots_v1.sh"
TOOLCHAIN_HELPER="${REPO_ROOT}/scripts/tools/ns_toolchain_bins_v1.sh"
PLIST_SRC="${REPO_ROOT}/scripts/tools/launchd/w3_seal_emitter_launchagent_v1.plist"
PLIST_DEST="${HOME}/Library/LaunchAgents/mswea.w3.seal.emitter.v1.plist"
LABEL="mswea.w3.seal.emitter.v1"
USER_ID="$(id -u)"

if [[ ! -f "${PLIST_SRC}" ]]; then
  echo "RESULT=FAIL reason=plist_missing"
  exit 2
fi
if [[ ! -f "${TOOLCHAIN_HELPER}" ]]; then
  echo "RESULT=FAIL reason=toolchain_helper_missing"
  exit 2
fi

set +e
source "${TOOLCHAIN_HELPER}"
rc=$?
set -e
if [[ $rc -ne 0 ]]; then
  echo "RESULT=FAIL reason=toolchain_helper_missing"
  exit 2
fi

mkdir -p "${HOME}/Library/LaunchAgents"
mkdir -p "${PROJECT_ROOT}/artifacts/w3_seal_writebacks"
sed -e "s#__PROJECT_ROOT__#${PROJECT_ROOT}#g" \
    -e "s#__GIT_BIN__#${GIT_BIN}#g" \
    -e "s#__PYTHON_BIN__#${PYTHON_BIN}#g" \
    "${PLIST_SRC}" > "${PLIST_DEST}"

launchctl bootout "gui/${USER_ID}/${LABEL}" >/dev/null 2>&1 || true
launchctl bootstrap "gui/${USER_ID}" "${PLIST_DEST}"
launchctl enable "gui/${USER_ID}/${LABEL}"

echo "RESULT=PASS"
