#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"

WORKDIR="$(mktemp -d)"
trap 'rm -rf "${WORKDIR}"' EXIT

mkdir -p "${WORKDIR}/scripts/auto" "${WORKDIR}/scripts/tools"
cp "${ROOT}/scripts/__init__.py" "${WORKDIR}/scripts/"
cp "${ROOT}/scripts/auto/__init__.py" "${WORKDIR}/scripts/auto/"
cp "${ROOT}/scripts/tools/__init__.py" "${WORKDIR}/scripts/tools/"
cp "${ROOT}/scripts/auto/queue_runner_v1.py" "${WORKDIR}/scripts/auto/"
cp "${ROOT}/scripts/tools/mswea_040_canonical_key_v1.py" "${WORKDIR}/scripts/tools/"
cp "${ROOT}/scripts/tools/mswea_040_entry_dedup_v1.py" "${WORKDIR}/scripts/tools/"

mkdir -p "${WORKDIR}/artifacts/inbox" "${WORKDIR}/artifacts/task_queue" "${WORKDIR}/artifacts/canonical_index"
cat > "${WORKDIR}/artifacts/inbox/guard_fail_stdout.txt" <<'EOF'
=== SOME GUARD ===
FAIL: something broke
exit=1
scripts/guards/ns_example_guard_v1_run_all.sh
EOF

OUT1="$(cd "${WORKDIR}" && python3 -m scripts.auto.queue_runner_v1)"
OUT2="$(cd "${WORKDIR}" && python3 -m scripts.auto.queue_runner_v1)"

printf "%s\n" "${OUT1}"
printf "%s\n" "${OUT2}"

KEY="$(printf "%s\n" "${OUT1}" | sed -n 's/^ACCEPT canonical_key=\([0-9a-f]\{64\}\).*/\1/p')"
if [[ -z "${KEY}" ]]; then
  echo "FAIL: missing ACCEPT canonical_key"
  exit 1
fi

if ! printf "%s\n" "${OUT2}" | grep -q "^REJECT_DUP canonical_key=${KEY} "; then
  echo "FAIL: missing REJECT_DUP for same canonical_key"
  exit 1
fi

INDEX_PATH="${WORKDIR}/artifacts/canonical_index/index.json"
if [[ ! -f "${INDEX_PATH}" ]]; then
  echo "FAIL: missing canonical index"
  exit 1
fi

COUNT="$(python3 - <<'PY' "${INDEX_PATH}"
import json, sys
path = sys.argv[1]
data = json.load(open(path, "r", encoding="utf-8"))
print(len(data))
PY
)"

INDEX_KEY_COUNT="INDEX_ENTRY_COUNT canonical_key=${KEY} count=${COUNT}"
echo "${INDEX_KEY_COUNT}"

if [[ "${COUNT}" != "1" ]]; then
  echo "FAIL: index count expected 1"
  exit 1
fi

if ! python3 - <<'PY' "${INDEX_PATH}" "${KEY}"
import json, sys
path, key = sys.argv[1], sys.argv[2]
data = json.load(open(path, "r", encoding="utf-8"))
raise SystemExit(0 if key in data else 1)
PY
then
  echo "FAIL: canonical_key missing from index"
  exit 1
fi

echo "=== PASS ==="
