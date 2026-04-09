#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CANONICAL="${ROOT}/scripts/dev/wave2_gates.sh"

usage() {
  echo "usage: bash scripts/dev/wave2_gates.sh g0|g1|g2|g3|all"
}

if [[ $# -ne 1 ]]; then
  usage
  exit 1
fi

gate="$1"
case "${gate}" in
  g0|g1)
    echo "stub gate ${gate}: no-op (offline validation)"
    exit 0
    ;;
  g2)
    targets=()
    if [[ -d "${ROOT}/backend" ]]; then
      targets+=("${ROOT}/backend")
    fi
    if [[ -d "${ROOT}/scripts" ]]; then
      targets+=("${ROOT}/scripts")
    fi
    if [[ -f "${ROOT}/codex_helper.py" ]]; then
      targets+=("${ROOT}/codex_helper.py")
    fi
    if [[ -f "${ROOT}/evd_pack.sh" ]]; then
      targets+=("${ROOT}/evd_pack.sh")
    fi
    if [[ -f "${ROOT}/evd_pack_all.sh" ]]; then
      targets+=("${ROOT}/evd_pack_all.sh")
    fi

    targets_csv=""
    if [[ ${#targets[@]} -gt 0 ]]; then
      targets_csv="$(IFS=,; echo "${targets[*]}")"
    fi

    set +e
    compile_out="$(python3 -m compileall -q -x '/\.venv/|/node_modules/' "${targets[@]}" 2>&1)"
    compile_status=$?
    set -e

    echo "GATE_ID=G2"
    echo "G2_CHECK=python_compileall"
    echo "G2_TARGETS=${targets_csv}"

    if [[ "${compile_status}" -eq 0 ]]; then
      echo "G2_RESULT=PASS"
      echo "G2_REASON=ok"
      exit 0
    fi

    echo "G2_RESULT=FAIL"
    echo "G2_REASON=python_compile_failed"

    ts="$(date -u +%Y%m%dT%H%M%SZ)"
    receipt_dir="${ROOT}/artifacts/wave2_gates/g2_failures"
    mkdir -p "${receipt_dir}"
    receipt_path="${receipt_dir}/${ts}.json"

    printf "%s" "${compile_out}" | python3 - "${receipt_path}" "${ts}" "${compile_status}" "${targets_csv}" <<'PY'
import json
import sys

path = sys.argv[1]
ts = sys.argv[2]
exit_code = int(sys.argv[3])
targets_csv = sys.argv[4]
stdout_tail = sys.stdin.read()
if len(stdout_tail) > 2000:
    stdout_tail = stdout_tail[-2000:]
payload = {
    "gate": "g2",
    "ts_utc": ts,
    "reason": "python_compile_failed",
    "targets": [t for t in targets_csv.split(",") if t],
    "exit_code": exit_code,
    "stdout_tail": stdout_tail,
}
with open(path, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write("\n")
PY

    echo "G2_RECEIPT_PATH=${receipt_path}"
    echo "G2_RECEIPT_OK=true"
    exit 1
    ;;
  g3)
    echo "GATE_ID=G3"
    ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
    TESTS_DIR="${ROOT}/backend/tests"
    OUTDIR="${ROOT}/artifacts/wave2_gates/g3_failures"
    mkdir -p "${OUTDIR}"

    PY_CANDIDATES=(
      "${ROOT}/backend/.venv/bin/python"
      "${ROOT}/backend/venv/bin/python"
      "${ROOT}/backend/.venv/bin/python3"
      "${ROOT}/backend/venv/bin/python3"
    )

    PY_BIN=""
    for p in "${PY_CANDIDATES[@]}"; do
      if [[ -x "${p}" ]]; then
        PY_BIN="${p}"
        break
      fi
    done

    TS="$(date -u +%Y%m%dT%H%M%SZ)"
    TMP_STDOUT="$(mktemp)"
    TMP_STDERR="$(mktemp)"
    RECEIPT="${OUTDIR}/${TS}.json"

    echo "G3_CHECK=python_unittest_discover"
    echo "G3_TARGETS=${TESTS_DIR}"
    G3_PYTHON_BIN="${PY_BIN}"
    if [[ -n "${PY_BIN}" ]]; then
      G3_PY_VERSION="$("${PY_BIN}" -V 2>&1 | tr -d '\r')"
      set +e
      "${PY_BIN}" -c 'import pytest; print(getattr(pytest,"__version__", "unknown"))' >/dev/null 2>&1
      import_rc=$?
      set -e
      if [[ "${import_rc}" -eq 0 ]]; then
        G3_IMPORT_PYTEST="PASS"
      else
        G3_IMPORT_PYTEST="FAIL"
      fi
    else
      G3_PY_VERSION="unknown"
      G3_IMPORT_PYTEST="FAIL"
      import_rc=1
    fi
    echo "G3_PYTHON_BIN=${G3_PYTHON_BIN}"
    echo "G3_PY_VERSION=${G3_PY_VERSION}"
    echo "G3_IMPORT_PYTEST=${G3_IMPORT_PYTEST}"

    if [[ -z "${PY_BIN}" ]]; then
      echo "G3_RESULT=FAIL"
      echo "G3_REASON=missing_backend_venv"
      python3 - <<PY
import json,sys
json.dump({
  "gate":"g3",
  "exit_code":1,
  "reason":"missing_backend_venv",
  "tests_dir":"${TESTS_DIR}",
  "python_bin":"${G3_PYTHON_BIN}",
  "python_version":"${G3_PY_VERSION}",
  "import_pytest":"${G3_IMPORT_PYTEST}",
  "stderr_tail":"",
  "stdout_tail":"",
  "ts_utc":"${TS}"
}, open("${RECEIPT}","w"), indent=2)
print("${RECEIPT}")
PY
      exit 1
    fi

    WHEELHOUSE="${ROOT}/backend/vendor"
    REQUIRED_WHEELS=(
      "pytest-*.whl"
      "pluggy-*.whl"
      "iniconfig-*.whl"
      "packaging-*.whl"
      "pygments-*.whl"
    )

    missing_wheels=()
    if [[ ! -d "${WHEELHOUSE}" ]]; then
      missing_wheels+=("wheelhouse_missing")
    else
      for pattern in "${REQUIRED_WHEELS[@]}"; do
        if ! ls "${WHEELHOUSE}"/${pattern} >/dev/null 2>&1; then
          missing_wheels+=("${pattern}")
        fi
      done
    fi

    if [[ ${#missing_wheels[@]} -gt 0 ]]; then
      echo "G3_RESULT=FAIL"
      echo "G3_REASON=missing_offline_wheels"
      python3 - <<PY
import json
json.dump({
  "gate":"g3",
  "exit_code":1,
  "reason":"missing_offline_wheels",
  "tests_dir":"${TESTS_DIR}",
  "python_bin":"${G3_PYTHON_BIN}",
  "python_version":"${G3_PY_VERSION}",
  "import_pytest":"${G3_IMPORT_PYTEST}",
  "stderr_tail":"missing wheels: ${missing_wheels[*]}",
  "stdout_tail":"",
  "ts_utc":"${TS}"
}, open("${RECEIPT}","w"), indent=2)
print("${RECEIPT}")
PY
      exit 1
    fi

    if [[ "${import_rc}" -ne 0 ]]; then
      set +e
      "${PY_BIN}" -m pip install --no-index --find-links "${WHEELHOUSE}" pytest >/dev/null 2>&1
      install_rc=$?
      set -e
      if [[ "${install_rc}" -ne 0 ]]; then
        echo "G3_RESULT=FAIL"
        echo "G3_REASON=missing_offline_wheels"
        python3 - <<PY
import json
json.dump({
  "gate":"g3",
  "exit_code":${install_rc},
  "reason":"missing_offline_wheels",
  "tests_dir":"${TESTS_DIR}",
  "python_bin":"${G3_PYTHON_BIN}",
  "python_version":"${G3_PY_VERSION}",
  "import_pytest":"${G3_IMPORT_PYTEST}",
  "stderr_tail":"offline_install_failed",
  "stdout_tail":"",
  "ts_utc":"${TS}"
}, open("${RECEIPT}","w"), indent=2)
print("${RECEIPT}")
PY
        exit 1
      fi
    fi

    export PYTHONPATH="${ROOT}/backend"
    set +e
    "${PY_BIN}" -m unittest discover -s "${TESTS_DIR}" >"${TMP_STDOUT}" 2>"${TMP_STDERR}"
    RC=$?
    set -e

    if [[ ${RC} -eq 0 ]]; then
      echo "G3_RESULT=PASS"
      echo "G3_REASON=ok"
      rm -f "${TMP_STDOUT}" "${TMP_STDERR}"
      exit 0
    else
      echo "G3_RESULT=FAIL"
      echo "G3_REASON=unittest_failed"
      python3 - <<PY
import json
def tail(p, n=1200):
  try:
    t=open(p).read().splitlines()
    return "\n".join(t[-n:])
  except: return ""
json.dump({
  "gate":"g3",
  "exit_code":${RC},
  "reason":"unittest_failed",
  "tests_dir":"${TESTS_DIR}",
  "python_bin":"${G3_PYTHON_BIN}",
  "python_version":"${G3_PY_VERSION}",
  "import_pytest":"${G3_IMPORT_PYTEST}",
  "stderr_tail": tail("${TMP_STDERR}"),
  "stdout_tail": tail("${TMP_STDOUT}"),
  "ts_utc":"${TS}"
}, open("${RECEIPT}","w"), indent=2)
print("${RECEIPT}")
PY
      rm -f "${TMP_STDOUT}" "${TMP_STDERR}"
      exit 1
    fi
    ;;
  all)
    echo "stub gate ${gate}: not implemented in this environment"
    exit 1
    ;;
  *)
    usage
    exit 1
    ;;
esac
