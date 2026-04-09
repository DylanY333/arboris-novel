#!/usr/bin/env bash
# Check outbound DNS/TLS reachability for Codex CLI runtime.
set -euo pipefail

NETCHECK_DNS_OK="false"
NETCHECK_CURL_OK="false"
NETCHECK_OK="false"
NETCHECK_REASON="unknown"
TARGET_URL="${W3_CODEX_NETCHECK_URL:-https://chatgpt.com/backend-api/codex/models?client_version=0.98.0}"
TIMEOUT_S="${W3_CODEX_NETCHECK_TIMEOUT_S:-8}"

if python3 - <<'PY' >/dev/null 2>&1
import socket
socket.getaddrinfo("chatgpt.com", 443)
PY
then
  NETCHECK_DNS_OK="true"
fi

curl_status="000"
curl_err=""
if curl_status="$(curl -sS -o /dev/null -w '%{http_code}' --connect-timeout "${TIMEOUT_S}" --max-time "${TIMEOUT_S}" "${TARGET_URL}" 2>/tmp/w3_codex_netcheck.err)"; then
  NETCHECK_CURL_OK="true"
else
  curl_err="$(cat /tmp/w3_codex_netcheck.err 2>/dev/null || true)"
fi

echo "NETCHECK_DNS_OK=${NETCHECK_DNS_OK}"
echo "NETCHECK_CURL_OK=${NETCHECK_CURL_OK}"

if [[ "${NETCHECK_DNS_OK}" != "true" ]]; then
  NETCHECK_REASON="dns_failed"
  echo "NETCHECK_OK=${NETCHECK_OK}"
  echo "NETCHECK_REASON=${NETCHECK_REASON}"
  echo "RESULT=FAIL reason=${NETCHECK_REASON}"
  exit 1
fi
if [[ "${NETCHECK_CURL_OK}" != "true" ]]; then
  if echo "${curl_err}" | grep -qi "timed out"; then
    NETCHECK_REASON="timeout"
  elif echo "${curl_err}" | grep -qi "Could not resolve"; then
    NETCHECK_REASON="dns_failed"
  elif echo "${curl_err}" | grep -Eqi "reset|stream|disconnected|eof"; then
    NETCHECK_REASON="stream_disconnected"
  else
    NETCHECK_REASON="curl_failed"
  fi
  echo "NETCHECK_OK=${NETCHECK_OK}"
  echo "NETCHECK_REASON=${NETCHECK_REASON}"
  echo "RESULT=FAIL reason=${NETCHECK_REASON}"
  exit 1
fi

case "${curl_status}" in
  200|201|204|301|302|307|308)
    NETCHECK_OK="true"
    NETCHECK_REASON="ok"
    ;;
  401|403)
    NETCHECK_OK="false"
    NETCHECK_REASON="unauthorized"
    ;;
  *)
    NETCHECK_OK="false"
    NETCHECK_REASON="curl_failed"
    ;;
esac

echo "NETCHECK_OK=${NETCHECK_OK}"
echo "NETCHECK_REASON=${NETCHECK_REASON}"
if [[ "${NETCHECK_OK}" != "true" ]]; then
  echo "RESULT=FAIL reason=${NETCHECK_REASON}"
  exit 1
fi
echo "RESULT=PASS"
