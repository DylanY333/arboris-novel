#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"

required_env=(
  "PLANE_BASE"
  "PLANE_WORKSPACE_SLUG"
  "PLANE_PROJECT"
  "PLANE_STATE_UUID_INITIAL"
  "PLANE_STATE_UUID_FINAL"
  "PLANE_STATE_UUID_BLOCKED"
  "PLANE_MATCH_TOKEN"
  "PLANE_OUTPUT_DIR"
  "PLANE_REPO_ROOT"
)

for var in "${required_env[@]}"; do
  if [[ -z "${!var:-}" ]]; then
    echo "RESULT=FAIL reason=missing_env:${var}"
    exit 1
  fi
done

if [[ "${PLANE_BASE}" == "127.0.0.1:18080" || "${PLANE_BASE}" == "http://127.0.0.1:18080" || "${PLANE_BASE}" == "https://127.0.0.1:18080" ]]; then
  echo "RESULT=FAIL reason=invalid_plane_base:${PLANE_BASE}"
  exit 1
fi

token_path="${PLANE_TOKEN_PATH:-${HOME}/.config/plane/token}"
if [[ ! -f "${token_path}" ]]; then
  echo "RESULT=FAIL reason=missing_token:${token_path}"
  exit 1
fi

export SYSTEM_ROLE="MAC_B_PLANE"

payload_path="$(mktemp /tmp/close-loop-payload.XXXXXX)"
cat > "${payload_path}"

python3 "${PLANE_REPO_ROOT}/scripts/tools/plane_writeback_v1.py" \
  --payload-path "${payload_path}" \
  --output-dir "${PLANE_OUTPUT_DIR}" \
  --repo-root "${PLANE_REPO_ROOT}" \
  --plane-url "${PLANE_BASE}" \
  --api-key "$(cat "${token_path}")" \
  --workspace "${PLANE_WORKSPACE_SLUG}" \
  --project "${PLANE_PROJECT}" \
  --match-token "${PLANE_MATCH_TOKEN}" \
  --status-initial "${PLANE_STATE_UUID_INITIAL}" \
  --status-final "${PLANE_STATE_UUID_FINAL}" \
  --status-blocked "${PLANE_STATE_UUID_BLOCKED}" \
  ${PLANE_REGISTRY_PATH:+--registry-path "${PLANE_REGISTRY_PATH}"}
