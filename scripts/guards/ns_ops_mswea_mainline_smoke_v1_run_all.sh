#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="NS-OPS-MSWEA-INT-001"
POLICY_KEY="POLICY_NS_OPS_MSWEA_MAINLINE_SMOKE_V1"
RUNNER_LOG="$(mktemp)"

cleanup() {
  rm -f "${RUNNER_LOG}"
}
trap cleanup EXIT

pass() {
  echo "${POLICY_KEY}=PASS"
  echo "exit=0"
  exit 0
}

blocked() {
  echo "MAINLINE_SMOKE_STATUS=BLOCKED"
  echo "${POLICY_KEY}=BLOCKED"
  echo "exit=0"
  exit 0
}

fail() {
  echo "${POLICY_KEY}=FAIL"
  echo "exit=1"
  exit 1
}

echo "TASK_ID=${TASK_ID}"

./scripts/guards/mswea_workspace_roots_guard_v1_run_all.sh
./scripts/guards/mswea_legacy_boundary_guard_v1_run_all.sh

gate_output="$(python3 - <<'PY'
from tools.mswea.mswea_core.roadmap.dag_gate_v1 import gate_task_from_files

result = gate_task_from_files(".", "NS-OPS-MSWEA-INT-001")
missing = ",".join(result.get("missing_deps", []))
print(f"RESULT={result.get('result')}")
print(f"REASON={result.get('reason')}")
print(f"MISSING_DEPS={missing}")
PY
)"

gate_result="$(printf "%s\n" "${gate_output}" | rg -n '^RESULT=' | tail -n1 | sed 's/^RESULT=//')"
if [ "${gate_result}" = "BLOCKED" ]; then
  echo "DAG_STATUS=LOCKED"
  missing="$(printf "%s\n" "${gate_output}" | rg -n '^MISSING_DEPS=' | tail -n1 | sed 's/^MISSING_DEPS=//')"
  echo "MISSING_DEPENDENCIES=[${missing}]"
  blocked
fi

# Prefer the evidence meta guard; fallback only if missing.
CHOSEN_GUARD="./scripts/guards/ns_evidence_meta_guard_v1_run_all.sh"
if [ ! -f "${CHOSEN_GUARD}" ]; then
  CHOSEN_GUARD="./scripts/guards/ns_gov_gx_preflight_v1_run_all.sh"
fi

set +e
python3 scripts/tools/mswea_runner_v2.py --guard-path "${CHOSEN_GUARD}" | tee "${RUNNER_LOG}"
runner_status=${PIPESTATUS[0]}
set -e

ARTIFACT_DIR="$(rg -n '^ARTIFACT_DIR=' "${RUNNER_LOG}" | tail -n1 | sed 's/^.*ARTIFACT_DIR=//')"
if [ -z "${ARTIFACT_DIR}" ]; then
  if [ -d "artifacts/mswea/tasks" ]; then
    ARTIFACT_DIR="$(ls -dt artifacts/mswea/tasks/* 2>/dev/null | head -n1 || true)"
  fi
fi

if [ -z "${ARTIFACT_DIR}" ] || [ ! -d "${ARTIFACT_DIR}" ]; then
  fail
fi

if rg -nF "BLOCKED_BY_ENV_DRIFT=1" "${RUNNER_LOG}" >/dev/null; then
  blocked
fi
if [ "${runner_status}" -ne 0 ]; then
  fail
fi

python3 - "${ARTIFACT_DIR}" <<'PY'
import importlib.util
import sys
from pathlib import Path

job_dir = sys.argv[1]

def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

root = Path.cwd()
compiler = load_module(root / "tools/mswea/mswea_core/policy_pack/compiler_v1.py", "compiler_v1")
closeout = load_module(root / "tools/mswea/mswea_core/closeout/generator_v1.py", "generator_v1")

compiler.compile_policy_pack(job_dir)
closeout.generate_closeout(job_dir)
PY

if [ ! -f "${ARTIFACT_DIR}/policy_pack/pack_index.json" ]; then
  fail
fi
if [ ! -f "${ARTIFACT_DIR}/policy_pack/pack.md" ]; then
  fail
fi
if [ ! -f "${ARTIFACT_DIR}/policy_pack/pack_summary.md" ]; then
  fail
fi
if [ ! -f "${ARTIFACT_DIR}/closeout/closeout.json" ]; then
  fail
fi
if [ ! -f "${ARTIFACT_DIR}/closeout/closeout.md" ]; then
  fail
fi

pass
