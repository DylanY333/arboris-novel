#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BACKEND_DIR="${ROOT}/backend"
REQ_FILE="${BACKEND_DIR}/requirements.txt"

VENV_CREATED=false
DEPS_INSTALLED=false

VENV_DIR=""
if [[ -d "${BACKEND_DIR}/.venv" ]]; then
  VENV_DIR="${BACKEND_DIR}/.venv"
elif [[ -d "${BACKEND_DIR}/venv" ]]; then
  VENV_DIR="${BACKEND_DIR}/venv"
else
  VENV_DIR="${BACKEND_DIR}/.venv"
  python3 -m venv "${VENV_DIR}"
  VENV_CREATED=true
fi

PY_BIN=""
if [[ -x "${VENV_DIR}/bin/python" ]]; then
  PY_BIN="${VENV_DIR}/bin/python"
elif [[ -x "${VENV_DIR}/bin/python3" ]]; then
  PY_BIN="${VENV_DIR}/bin/python3"
fi

if [[ -z "${PY_BIN}" ]]; then
  echo "RESULT=FAIL reason=venv_python_missing" >&2
  exit 1
fi

"${PY_BIN}" -m pip install --upgrade pip >/dev/null

if [[ -f "${REQ_FILE}" ]]; then
  "${PY_BIN}" -m pip install -r "${REQ_FILE}"
  DEPS_INSTALLED=true
else
  "${PY_BIN}" -m pip install pytest fastapi
  DEPS_INSTALLED=true
fi

echo "VENV_CREATED=${VENV_CREATED}"
echo "DEPS_INSTALLED=${DEPS_INSTALLED}"
echo "PYTHON_BIN=${PY_BIN}"
echo "RESULT=PASS"
