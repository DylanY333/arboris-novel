#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SCRIPT_PATH="${ROOT}/scripts/tools/w3_codex_context_matrix_v1.sh"
ENV_HELPER="${ROOT}/scripts/tools/ns_codex_runtime_env_v1.sh"

W3_MATRIX_ENABLE_CODEX_EXEC="${W3_MATRIX_ENABLE_CODEX_EXEC:-0}"
W3_MATRIX_PROBE_TIMEOUT_SEC="${W3_MATRIX_PROBE_TIMEOUT_SEC:-8}"
W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC="${W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC:-12}"

run_with_timeout() {
  local sec="$1"
  shift
  perl -e '$SIG{ALRM}=sub{exit 124}; alarm shift; exec @ARGV;' "$sec" "$@"
}

if [[ "${W3_CONTEXT_PROBE_ONLY:-0}" == "1" ]]; then
  NET_DNS_STATUS="FAIL"
  NET_DNS_REASON="dns_failed"
  NET_HTTPS_STATUS="FAIL"
  NET_HTTPS_REASON="https_failed"
  AUTH_STATUS="FAIL"
  AUTH_REASON="auth_missing"
  CODEX_EXEC_STATUS="SKIP"
  CODEX_EXEC_REASON="disabled"

  dns_rc=0
  run_with_timeout "${W3_MATRIX_PROBE_TIMEOUT_SEC}" python3 - <<'PY' >/dev/null 2>&1 || dns_rc=$?
import socket
socket.getaddrinfo("api.openai.com", 443)
PY
  if [[ "${dns_rc}" -eq 0 ]]; then
    NET_DNS_STATUS="PASS"
    NET_DNS_REASON="ok"
  elif [[ "${dns_rc}" -eq 124 ]]; then
    NET_DNS_STATUS="TIMEOUT"
    NET_DNS_REASON="dns_timeout"
  fi

  https_rc=0
  http_code=""
  http_code="$(run_with_timeout "${W3_MATRIX_PROBE_TIMEOUT_SEC}" curl -sS -I -o /dev/null -w '%{http_code}' https://api.openai.com/v1/models 2>/dev/null)" || https_rc=$?
  if [[ "${https_rc}" -eq 0 ]]; then
    case "${http_code}" in
      200|201|204|301|302|307|308|401|403)
        NET_HTTPS_STATUS="PASS"
        NET_HTTPS_REASON="ok"
        ;;
      *)
        NET_HTTPS_STATUS="FAIL"
        NET_HTTPS_REASON="http_${http_code:-000}"
        ;;
    esac
  elif [[ "${https_rc}" -eq 124 ]]; then
    NET_HTTPS_STATUS="TIMEOUT"
    NET_HTTPS_REASON="https_timeout"
  fi

  if [[ -n "${CODEX_HOME:-}" && -r "${CODEX_HOME}/auth.json" && -s "${CODEX_HOME}/auth.json" ]]; then
    AUTH_STATUS="PASS"
    AUTH_REASON="ok"
  fi

  if [[ "${W3_MATRIX_ENABLE_CODEX_EXEC}" == "1" ]]; then
    CODEX_EXEC_STATUS="FAIL"
    CODEX_EXEC_REASON="codex_exec_failed"
    exec_rc=0
    exec_out=""
    exec_out="$(run_with_timeout "${W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC}" "${CODEX_BIN}" exec --json "Return exactly: OK" 2>&1)" || exec_rc=$?
    if [[ "${exec_rc}" -eq 0 ]] && echo "${exec_out}" | grep -Eq '(^|[^A-Z])OK([^A-Z]|$)'; then
      CODEX_EXEC_STATUS="PASS"
      CODEX_EXEC_REASON="ok"
    elif [[ "${exec_rc}" -eq 124 ]]; then
      CODEX_EXEC_STATUS="TIMEOUT"
      CODEX_EXEC_REASON="codex_exec_timeout"
    fi
  fi

  RESULT="PASS"
  REASON="ok"
  if [[ "${NET_DNS_STATUS}" != "PASS" ]]; then
    RESULT="FAIL"
    REASON="${NET_DNS_REASON}"
  elif [[ "${NET_HTTPS_STATUS}" != "PASS" ]]; then
    RESULT="FAIL"
    REASON="${NET_HTTPS_REASON}"
  elif [[ "${AUTH_STATUS}" != "PASS" ]]; then
    RESULT="FAIL"
    REASON="${AUTH_REASON}"
  elif [[ "${W3_MATRIX_ENABLE_CODEX_EXEC}" == "1" && "${CODEX_EXEC_STATUS}" != "PASS" ]]; then
    RESULT="FAIL"
    REASON="${CODEX_EXEC_REASON}"
  fi

  echo "NET_DNS_STATUS=${NET_DNS_STATUS}"
  echo "NET_DNS_REASON=${NET_DNS_REASON}"
  echo "NET_HTTPS_STATUS=${NET_HTTPS_STATUS}"
  echo "NET_HTTPS_REASON=${NET_HTTPS_REASON}"
  echo "AUTH_STATUS=${AUTH_STATUS}"
  echo "AUTH_REASON=${AUTH_REASON}"
  echo "CODEX_EXEC_STATUS=${CODEX_EXEC_STATUS}"
  echo "CODEX_EXEC_REASON=${CODEX_EXEC_REASON}"
  echo "RESULT=${RESULT}"
  echo "REASON=${REASON}"
  exit 0
fi

if [[ -f "${ENV_HELPER}" ]]; then
  # shellcheck disable=SC1090
  source "${ENV_HELPER}" >/dev/null || true
fi

CODEX_HOME="${CODEX_HOME:-/Users/dylanyeh/.cache/mswea/codex_home_auth}"
CODEX_BIN="${CODEX_BIN:-/Users/dylanyeh/.nvm/versions/node/v22.16.0/bin/codex}"
NODE_OPTIONS="${NODE_OPTIONS:---dns-result-order=ipv4first}"
export CODEX_HOME CODEX_BIN NODE_OPTIONS W3_MATRIX_ENABLE_CODEX_EXEC

TS_UTC="$(date -u +%Y%m%dT%H%M%SZ)"
OUT_DIR="${ROOT}/artifacts/codex_env_matrix/${TS_UTC}"
mkdir -p "${OUT_DIR}"

run_context() {
  local name="$1"
  local out_file="${OUT_DIR}/${name}.out"
  local rc=0

  case "${name}" in
    interactive)
      W3_CONTEXT_PROBE_ONLY=1 CODEX_HOME="${CODEX_HOME}" CODEX_BIN="${CODEX_BIN}" NODE_OPTIONS="${NODE_OPTIONS}" \
      W3_MATRIX_ENABLE_CODEX_EXEC="${W3_MATRIX_ENABLE_CODEX_EXEC}" W3_MATRIX_PROBE_TIMEOUT_SEC="${W3_MATRIX_PROBE_TIMEOUT_SEC}" \
      W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC="${W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC}" \
      bash "${SCRIPT_PATH}" >"${out_file}" 2>&1 || rc=$?
      ;;
    env_clean)
      env -i HOME="${HOME}" USER="${USER:-}" LOGNAME="${LOGNAME:-}" UID="${UID:-}" \
        PATH="/usr/bin:/bin:/usr/sbin:/sbin:$(dirname "${CODEX_BIN}")" \
        CODEX_HOME="${CODEX_HOME}" CODEX_BIN="${CODEX_BIN}" NODE_OPTIONS="${NODE_OPTIONS}" \
        W3_CONTEXT_PROBE_ONLY=1 W3_MATRIX_ENABLE_CODEX_EXEC="${W3_MATRIX_ENABLE_CODEX_EXEC}" \
        W3_MATRIX_PROBE_TIMEOUT_SEC="${W3_MATRIX_PROBE_TIMEOUT_SEC}" \
        W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC="${W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC}" \
        bash "${SCRIPT_PATH}" >"${out_file}" 2>&1 || rc=$?
      ;;
    launchd_asuser)
      launchctl asuser "${UID}" /usr/bin/env \
        HOME="${HOME}" USER="${USER:-}" LOGNAME="${LOGNAME:-}" UID="${UID}" \
        PATH="/usr/bin:/bin:/usr/sbin:/sbin:$(dirname "${CODEX_BIN}")" \
        CODEX_HOME="${CODEX_HOME}" CODEX_BIN="${CODEX_BIN}" NODE_OPTIONS="${NODE_OPTIONS}" \
        W3_CONTEXT_PROBE_ONLY=1 W3_MATRIX_ENABLE_CODEX_EXEC="${W3_MATRIX_ENABLE_CODEX_EXEC}" \
        W3_MATRIX_PROBE_TIMEOUT_SEC="${W3_MATRIX_PROBE_TIMEOUT_SEC}" \
        W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC="${W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC}" \
        bash "${SCRIPT_PATH}" >"${out_file}" 2>&1 || rc=$?
      ;;
    tmux_like)
      /usr/bin/env \
        HOME="${HOME}" USER="${USER:-}" LOGNAME="${LOGNAME:-}" UID="${UID}" \
        PATH="/usr/bin:/bin:/usr/sbin:/sbin:$(dirname "${CODEX_BIN}")" \
        CODEX_HOME="${CODEX_HOME}" CODEX_BIN="${CODEX_BIN}" NODE_OPTIONS="${NODE_OPTIONS}" \
        W3_CONTEXT_PROBE_ONLY=1 W3_MATRIX_ENABLE_CODEX_EXEC="${W3_MATRIX_ENABLE_CODEX_EXEC}" \
        W3_MATRIX_PROBE_TIMEOUT_SEC="${W3_MATRIX_PROBE_TIMEOUT_SEC}" \
        W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC="${W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC}" \
        /bin/zsh -lc "bash '${SCRIPT_PATH}'" >"${out_file}" 2>&1 || rc=$?
      ;;
    *)
      echo "RESULT=FAIL" > "${out_file}"
      echo "REASON=unknown_context" >> "${out_file}"
      rc=1
      ;;
  esac
  echo "${rc}" > "${OUT_DIR}/${name}.rc"
}

for ctx in interactive env_clean launchd_asuser tmux_like; do
  run_context "${ctx}"
done

matrix_json="${OUT_DIR}/matrix.json"
summary_txt="${OUT_DIR}/matrix.summary.txt"

python3 - <<'PY' "${OUT_DIR}" "${CODEX_BIN}" "${CODEX_HOME}" "${matrix_json}" "${summary_txt}" "${W3_MATRIX_ENABLE_CODEX_EXEC}"
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

out_dir = Path(sys.argv[1])
codex_bin = sys.argv[2]
codex_home = sys.argv[3]
matrix_json = Path(sys.argv[4])
summary_txt = Path(sys.argv[5])
enable_exec = int(sys.argv[6])

contexts = ["interactive", "env_clean", "launchd_asuser", "tmux_like"]
rows = []
failed = []
reasons = {}

for name in contexts:
    out = out_dir / f"{name}.out"
    data = {}
    if out.exists():
        for line in out.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                data[k.strip()] = v.strip()

    net_dns = {
        "status": data.get("NET_DNS_STATUS", "FAIL"),
        "reason": data.get("NET_DNS_REASON", "dns_failed"),
    }
    net_https = {
        "status": data.get("NET_HTTPS_STATUS", "FAIL"),
        "reason": data.get("NET_HTTPS_REASON", "https_failed"),
    }
    auth = {
        "status": data.get("AUTH_STATUS", "FAIL"),
        "reason": data.get("AUTH_REASON", "auth_missing"),
    }

    row = {
        "context_id": name,
        "net_dns": net_dns,
        "net_https": net_https,
        "auth": auth,
    }

    if enable_exec == 1:
        row["codex_exec"] = {
            "status": data.get("CODEX_EXEC_STATUS", "FAIL"),
            "reason": data.get("CODEX_EXEC_REASON", "codex_exec_failed"),
        }

    statuses = [net_dns["status"], net_https["status"], auth["status"]]
    if enable_exec == 1:
        statuses.append(row["codex_exec"]["status"])

    if any(s in ("FAIL", "TIMEOUT") for s in statuses):
        failed.append(name)
        if net_dns["status"] in ("FAIL", "TIMEOUT"):
            reasons[name] = net_dns["reason"]
        elif net_https["status"] in ("FAIL", "TIMEOUT"):
            reasons[name] = net_https["reason"]
        elif auth["status"] in ("FAIL", "TIMEOUT"):
            reasons[name] = auth["reason"]
        elif enable_exec == 1 and row["codex_exec"]["status"] in ("FAIL", "TIMEOUT"):
            reasons[name] = row["codex_exec"]["reason"]
        else:
            reasons[name] = "unknown"

    rows.append(row)

payload = {
    "schema": "w3_codex_context_matrix_v1",
    "ts_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
    "enable_codex_exec": enable_exec,
    "codex_bin": codex_bin,
    "codex_home": codex_home,
    "contexts": rows,
    "failed_contexts": failed,
    "reasons_by_context": reasons,
    "result": "PASS" if not failed else "FAIL",
}
matrix_json.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

lines = [
    f"MATRIX_RESULT={payload['result']}",
    f"ENABLE_CODEX_EXEC={enable_exec}",
    f"CODEX_BIN={codex_bin}",
    f"CODEX_HOME={codex_home}",
]
for row in rows:
    msg = (
        f"{row['context_id']}: DNS={row['net_dns']['status']}({row['net_dns']['reason']}) "
        f"HTTPS={row['net_https']['status']}({row['net_https']['reason']}) "
        f"AUTH={row['auth']['status']}({row['auth']['reason']})"
    )
    if enable_exec == 1:
        ce = row.get("codex_exec", {"status": "SKIP", "reason": "disabled"})
        msg += f" CODEX_EXEC={ce['status']}({ce['reason']})"
    lines.append(msg)
summary_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")
PY

mkdir -p "${ROOT}/artifacts/codex_env_matrix"
cp -f "${matrix_json}" "${ROOT}/artifacts/codex_env_matrix/latest.json"
cp -f "${summary_txt}" "${ROOT}/artifacts/codex_env_matrix/latest.summary.txt"

result="$(python3 - <<'PY' "${matrix_json}"
import json,sys
print(json.load(open(sys.argv[1], encoding='utf-8')).get('result','FAIL'))
PY
)"
echo "MATRIX_PATH=${matrix_json}"
echo "SUMMARY_PATH=${summary_txt}"
echo "CODEX_BIN=${CODEX_BIN}"
echo "CODEX_HOME=${CODEX_HOME}"
echo "ENABLE_CODEX_EXEC=${W3_MATRIX_ENABLE_CODEX_EXEC}"
if [[ "${result}" == "PASS" ]]; then
  echo "RESULT=PASS"
else
  echo "RESULT=FAIL reason=codex_context_matrix_failed"
  exit 1
fi
