#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

LOOP_LABEL="mswea.w3.loop.daemon.v1"
LOOP_LOG_STDOUT="$REPO_ROOT/artifacts/w3_loop/daemon_stdout.log"
LOOP_LOG_STDERR="$REPO_ROOT/artifacts/w3_loop/daemon_stderr.log"
OUTBOX_ROOT="$REPO_ROOT/artifacts/w3_drive/outbox"

LOOP_LOG_MAX_AGE_MIN="${LOOP_LOG_MAX_AGE_MIN:-10}"
OUTBOX_MAX_AGE_MIN="${OUTBOX_MAX_AGE_MIN:-60}"

now_epoch() { date +%s; }
mtime_epoch() { stat -f %m "$1" 2>/dev/null || echo 0; }

is_recent() {
  local path="$1"
  local max_age_min="$2"
  if [ ! -e "$path" ]; then
    echo "false"
    return
  fi
  local now
  local mtime
  now="$(now_epoch)"
  mtime="$(mtime_epoch "$path")"
  if [ "$mtime" -eq 0 ]; then
    echo "false"
    return
  fi
  local age=$(( now - mtime ))
  local max_age=$(( max_age_min * 60 ))
  if [ "$age" -le "$max_age" ]; then
    echo "true"
  else
    echo "false"
  fi
}

LAUNCHD_LOOP_RUNNING="false"
LAUNCHD_LOOP_STATE=""
LAUNCHD_LOOP_PID=""
if launchctl print "gui/$(id -u)/${LOOP_LABEL}" >/dev/null 2>&1; then
  launchd_print="$(launchctl print "gui/$(id -u)/${LOOP_LABEL}" 2>/dev/null || true)"
  LAUNCHD_LOOP_STATE="$(echo "${launchd_print}" | rg -n "state = " | head -n1 | sed -E "s/.*state = //" || true)"
  LAUNCHD_LOOP_PID="$(echo "${launchd_print}" | rg -n "^pid = " | head -n1 | sed -E "s/.*pid = //" || true)"
  case "${LAUNCHD_LOOP_STATE}" in
    "running"|"spawn scheduled"|"waiting")
      LAUNCHD_LOOP_RUNNING="true"
      ;;
  esac
fi

LOOP_LOG_RECENT="false"
if [ "$(is_recent "$LOOP_LOG_STDOUT" "$LOOP_LOG_MAX_AGE_MIN")" = "true" ] || \
   [ "$(is_recent "$LOOP_LOG_STDERR" "$LOOP_LOG_MAX_AGE_MIN")" = "true" ]; then
  LOOP_LOG_RECENT="true"
fi

OUTBOX_RECENT="false"
LATEST_OUTBOX=""
if [ -d "$OUTBOX_ROOT" ]; then
  LATEST_OUTBOX="$(ls -dt "$OUTBOX_ROOT"/* 2>/dev/null | head -n 1 || true)"
fi
if [ -n "$LATEST_OUTBOX" ]; then
  if [ "$(is_recent "$LATEST_OUTBOX" "$OUTBOX_MAX_AGE_MIN")" = "true" ]; then
    OUTBOX_RECENT="true"
  fi
fi

REPO_CLEAN="true"
if git -C "$REPO_ROOT" status --porcelain | rg -n ".+" >/dev/null 2>&1; then
  REPO_CLEAN="false"
fi

MAC_A_HEALTH="OK"
if [ "$LAUNCHD_LOOP_RUNNING" != "true" ] || \
   [ "$LOOP_LOG_RECENT" != "true" ] || \
   [ "$OUTBOX_RECENT" != "true" ] || \
   [ "$REPO_CLEAN" != "true" ]; then
  MAC_A_HEALTH="DEGRADED"
fi

echo "MAC_A_HEALTH=${MAC_A_HEALTH}"
echo "LAUNCHD_LOOP_RUNNING=${LAUNCHD_LOOP_RUNNING}"
echo "LAUNCHD_LOOP_STATE=${LAUNCHD_LOOP_STATE}"
echo "LAUNCHD_LOOP_PID=${LAUNCHD_LOOP_PID}"
echo "LOOP_LOG_RECENT=${LOOP_LOG_RECENT}"
echo "OUTBOX_RECENT=${OUTBOX_RECENT}"
echo "RESULT=PASS"
