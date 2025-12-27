#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== NS-P0-DELIVERY-GATE-v1 | RUN_ALL ==="
echo "root=$ROOT"

# Resolve rg deterministically for LaunchAgent runs.
if [[ -x "/opt/homebrew/bin/rg" ]]; then
  RG_BIN="/opt/homebrew/bin/rg"
elif command -v rg >/dev/null 2>&1; then
  RG_BIN="rg"
else
  echo "FAIL: rg not found"
  exit 1
fi

# Non-blocking by default; set P0_GATE_BLOCK=1 to enforce.
BLOCK_MODE="${P0_GATE_BLOCK:-0}"

failures=()
CUR_BRANCH="$(git branch --show-current)"
HEAD_SHA="$(git rev-parse --short HEAD)"
P0_TAGS=(
  "NS-PE-911-E2E-FullLoop-v1"
  "NS-UX-120-Consume-Snapshot-SSOT-v1"
)
INDEX_PATH="data/snapshots/snapshot_index.json"
DEMO_FIXTURE_PATH="data/fixtures/p0_e2e_demo_inputs_v1.json"
EXPECTED_PRODUCER_TASK="NS-PE-911-E2E-FullLoop-v1"

run_full_loop_check() {
  python - <<'PY'
import json
from app.services.prompt_engine.e2e_full_loop_v1 import run_full_loop

with open("data/fixtures/p0_e2e_demo_inputs_v1.json", "r", encoding="utf-8") as handle:
    fixture = json.load(handle)

allowed_keys = {"author_input", "payload_v3"}
if not isinstance(fixture, dict) or not set(fixture.keys()).issubset(allowed_keys):
    raise SystemExit(2)

payload = fixture.get("payload_v3") or {}
if not isinstance(payload, dict):
    raise SystemExit(2)

payload_allowed = {"template_context", "orchestrator_context"}
if not set(payload.keys()).issubset(payload_allowed):
    raise SystemExit(2)

out1 = run_full_loop(payload_v3=payload)
out2 = run_full_loop(payload_v3=payload)

same = out1 == out2 and out1.get("sha256") == out2.get("sha256")
print("snapshot_sha256_1=%s" % out1.get("sha256"))
print("snapshot_sha256_2=%s" % out2.get("sha256"))
if not same:
    raise SystemExit(2)
PY
}

echo "--- P0: NS-PE-911 deterministic replay ---"
echo "DEMO_INPUTS_FIXTURE=${DEMO_FIXTURE_PATH}"
if ! PYTHONPATH=backend run_full_loop_check; then
  failures+=("NS-PE-911 deterministic replay")
fi

echo "--- P0: WritingDesk consume-only guard ---"
if ! bash scripts/guards/ns_ux_120_consume_snapshot_v1_run_all.sh; then
  failures+=("WritingDesk consume-only guard")
fi

echo "--- P0: WritingDesk E2E smoke guard ---"
if ! bash scripts/guards/ns_ux_125_e2e_smoke_v1_run_all.sh; then
  failures+=("WritingDesk E2E smoke guard")
fi

echo "--- P0: Orchestrator carriers (groups + decision_trace) ---"
if ! "$RG_BIN" -n "class AuthorOrchestratorV3Context" -n backend/app/schemas/rag_author.py >/dev/null; then
  failures+=("Orchestrator context class missing")
else
  if ! "$RG_BIN" -n "groups:.*AuthorRagPatternGroup" backend/app/schemas/rag_author.py >/dev/null; then
    failures+=("Orchestrator groups carrier missing")
  fi
  if ! "$RG_BIN" -n "decision_trace" backend/app/schemas/rag_author.py >/dev/null; then
    failures+=("Orchestrator decision_trace carrier missing")
  fi
fi

echo "--- P0: snapshot index verification ---"
if ! python - <<'PY'
import hashlib
import json
import os
import sys

root = os.environ.get("ROOT", ".")
index_path = os.path.join(root, os.environ.get("INDEX_PATH", "data/snapshots/snapshot_index.json"))
expected_task = os.environ.get("EXPECTED_PRODUCER_TASK", "")

if not os.path.isfile(index_path):
    print(f"FAIL: snapshot index missing: {index_path}")
    sys.exit(2)

with open(index_path, "r", encoding="utf-8") as handle:
    data = json.load(handle)

if data.get("version") != "v1":
    print("FAIL: snapshot index version mismatch")
    sys.exit(2)

snapshots = data.get("snapshots")
if not isinstance(snapshots, list) or not snapshots:
    print("FAIL: snapshot index empty")
    sys.exit(2)

latest = snapshots[0]
required = ("snapshot_id", "snapshot_sha256", "relative_path", "producer_task_id")
for key in required:
    value = latest.get(key)
    if not isinstance(value, str) or not value.strip():
        print(f"FAIL: latest entry missing {key}")
        sys.exit(2)

relative_path = latest["relative_path"].lstrip("/")
snapshot_path = os.path.join(root, relative_path)
if not os.path.isfile(snapshot_path):
    print(f"FAIL: snapshot file missing: {snapshot_path}")
    sys.exit(2)

sha = hashlib.sha256()
with open(snapshot_path, "rb") as handle:
    for chunk in iter(lambda: handle.read(8192), b""):
        sha.update(chunk)
calc = sha.hexdigest()
if calc != latest["snapshot_sha256"]:
    print("FAIL: snapshot_sha256 mismatch")
    sys.exit(2)

if expected_task and latest["producer_task_id"] != expected_task:
    print("FAIL: producer_task_id mismatch")
    sys.exit(2)

print("OK: snapshot index verified")
PY
then
  failures+=("Snapshot index verification failed")
fi

if [[ "$CUR_BRANCH" == task/* ]]; then
  echo "--- P0: task branch retag verification ---"
  echo "branch=$CUR_BRANCH head=$HEAD_SHA"
  for tag in "${P0_TAGS[@]}"; do
    if ! git rev-parse -q --verify "refs/tags/${tag}^{}" >/dev/null; then
      failures+=("Retag missing tag: $tag")
      continue
    fi
    TAG_SHA="$(git rev-parse --short "refs/tags/${tag}^{}")"
    echo "tag=$tag tag_commit=$TAG_SHA"
    if [[ "$TAG_SHA" != "$HEAD_SHA" ]]; then
      failures+=("Retag tag not at HEAD: $tag")
    fi
  done
  if (( ${#failures[@]} == 0 )); then
    echo "RETAG_EXECUTED=1"
  fi
fi

if (( ${#failures[@]} > 0 )); then
  echo "--- P0 gate failures ---"
  printf '%s\n' "${failures[@]}"
  if [[ "$BLOCK_MODE" == "1" ]]; then
    echo "FAIL: P0 gate blocking enabled"
    exit 1
  fi
  echo "NON-BLOCKING: P0 gate failures reported"
  exit 0
fi

echo "PASS"
exit 0
