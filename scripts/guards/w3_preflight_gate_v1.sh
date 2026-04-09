#!/usr/bin/env bash
set -euo pipefail

MARKER_PREFIX="W3_PREFLIGHT"
TARGET="api.openai.com"
URL="https://api.openai.com/v1/models"

CODEX_HOME_DEFAULT="$HOME/.cache/mswea/codex_home_auth"
export CODEX_HOME="${CODEX_HOME:-$CODEX_HOME_DEFAULT}"

echo "=== ${MARKER_PREFIX}:BEGIN ==="
echo "${MARKER_PREFIX}_CODEX_HOME=$CODEX_HOME"

# 0) auth.json must exist
AUTH_JSON="$CODEX_HOME/auth.json"
if [ ! -s "$AUTH_JSON" ]; then
  echo "${MARKER_PREFIX}_AUTH_OK=false"
  echo "${MARKER_PREFIX}_FAIL_REASON=auth_missing"
  echo "=== ${MARKER_PREFIX}:END ==="
  exit 42
fi
echo "${MARKER_PREFIX}_AUTH_OK=true"

# 1) DNS check (retry + fallback)
dns_ok=false
dns_err=""

for i in 1 2 3; do
  out="$(/usr/bin/nslookup "$TARGET" 2>&1 || true)"
  if echo "$out" | grep -qE 'Non-authoritative answer:|Name:|Address:'; then
    dns_ok=true
    break
  fi
  dns_err="$out"
  sleep 1
done

if [ "$dns_ok" = false ]; then
  for i in 1 2 3; do
    out="$(/usr/bin/dscacheutil -q host -a name "$TARGET" 2>&1 || true)"
    if echo "$out" | grep -q 'ip_address:'; then
      dns_ok=true
      break
    fi
    dns_err="$out"
    sleep 1
  done
fi

if [ "$dns_ok" = true ]; then
  echo "${MARKER_PREFIX}_DNS_OK=true"
else
  echo "${MARKER_PREFIX}_DNS_OK=false"
  echo "${MARKER_PREFIX}_FAIL_REASON=dns_fail"
  echo "== DNS_LAST_ERROR_BEGIN =="
  echo "$dns_err" | sed -n '1,120p'
  echo "== DNS_LAST_ERROR_END =="
  echo "=== ${MARKER_PREFIX}:END ==="
  exit 43
fi

# 2) Outbound / TLS connect (retry; 401/404/200 ok)
out_ok=false
out_err=""

for i in 1 2 3; do
  OUT="$(/usr/bin/curl -I --connect-timeout 5 --max-time 25 "$URL" 2>&1 || true)"
  echo "$OUT" | sed -n '1,12p'
  if echo "$OUT" | grep -Eq '^HTTP/'; then
    out_ok=true
    break
  fi
  out_err="$OUT"
  sleep 2
done

# Fallback: if DNS appears blocked, try --resolve with known good IPs
if [ "$out_ok" = false ]; then
  for ip in 162.159.140.245 172.66.0.243; do
    OUT="$(/usr/bin/curl -I --connect-timeout 5 --max-time 25 --resolve "api.openai.com:443:$ip" "$URL" 2>&1 || true)"
    echo "$OUT" | sed -n '1,12p'
    if echo "$OUT" | grep -Eq '^HTTP/'; then
      out_ok=true
      echo "${MARKER_PREFIX}_OUTBOUND_FALLBACK_RESOLVE_IP=$ip"
      break
    fi
    out_err="$OUT"
    sleep 1
  done
fi

if [ "$out_ok" = true ]; then
  echo "${MARKER_PREFIX}_OUTBOUND_OK=true"
else
  echo "${MARKER_PREFIX}_OUTBOUND_OK=false"
  echo "${MARKER_PREFIX}_FAIL_REASON=outbound_fail"
  echo "== OUTBOUND_LAST_ERROR_BEGIN =="
  echo "$out_err" | sed -n '1,120p'
  echo "== OUTBOUND_LAST_ERROR_END =="
  echo "=== ${MARKER_PREFIX}:END ==="
  exit 45
fi

# 3) Optional: workspace cleanliness check
STRICT="${W3_PREFLIGHT_STRICT:-0}"
if [ "$STRICT" = "1" ]; then
  if [ -n "$(git status --porcelain)" ]; then
    echo "${MARKER_PREFIX}_WORKSPACE_OK=false"
    echo "${MARKER_PREFIX}_FAIL_REASON=workspace_dirty"
    echo "=== ${MARKER_PREFIX}:END ==="
    exit 46
  fi
  echo "${MARKER_PREFIX}_WORKSPACE_OK=true"
else
  echo "${MARKER_PREFIX}_WORKSPACE_OK=skip"
fi

echo "${MARKER_PREFIX}_RESULT=PASS"
echo "=== ${MARKER_PREFIX}:END ==="
exit 0
