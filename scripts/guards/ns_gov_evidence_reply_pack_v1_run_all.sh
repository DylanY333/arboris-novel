#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "=== NS-GOV-EVIDENCE-REPLY-PACK-v1 | RUN_ALL ==="
ROOT="$(git rev-parse --show-toplevel)"
echo "root=${ROOT}"
cd "$ROOT"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain

echo
echo "=== EVD-0 scope guard (tracked + untracked, file-level, ignore caches) ==="

allowed_file() {
  case "$1" in
    scripts/release/evidence_reply_pack.sh) return 0 ;;
    scripts/guards/ns_gov_evidence_reply_pack_v1_run_all.sh) return 0 ;;
    *) return 1 ;;
  esac
}

ignored_file() {
  case "$1" in
    */__pycache__/*) return 0 ;;
    *.pyc) return 0 ;;
    */.pytest_cache/*) return 0 ;;
    *) return 1 ;;
  esac
}

changed="$(
  git status --porcelain | awk '{print $2}' | sed '/^$/d' | while IFS= read -r p; do
    if [ -d "$p" ]; then
      find "$p" -type f
    else
      echo "$p"
    fi
  done | while IFS= read -r f; do
    ignored_file "$f" && continue
    echo "$f"
  done | sort -u
)"

echo "changed:"
if [ -z "$changed" ]; then
  echo "  (none)"
else
  printf "%s\n" "$changed" | sed 's/^/  - /'
fi

bad=""
while IFS= read -r f; do
  [ -z "$f" ] && continue
  if ! allowed_file "$f"; then
    bad="${bad}${f}"$'\n'
  fi
done <<< "$changed"

if [ -n "$bad" ]; then
  echo "FAIL: workspace not clean: out-of-scope file(s) detected:"
  printf "%s" "$bad" | sed '/^$/d' | sed 's/^/  - /'
  exit 1
fi
echo "OK: scope clean"

echo
echo "=== EVD-1 helper exists + executable ==="
test -f scripts/release/evidence_reply_pack.sh || { echo "FAIL: missing helper"; exit 1; }
test -x scripts/release/evidence_reply_pack.sh || { echo "FAIL: helper not executable"; exit 1; }
echo "OK: helper present"

echo
echo "=== EVD-2 static structure checks ==="
rg -n '=== Evidence \(Script-Only\) ===' scripts/release/evidence_reply_pack.sh >/dev/null || { echo "FAIL: missing header"; exit 1; }
rg -n '=== Script Stdout \(verbatim\) ===' scripts/release/evidence_reply_pack.sh >/dev/null || { echo "FAIL: missing header"; exit 1; }
rg -n '```bash' scripts/release/evidence_reply_pack.sh >/dev/null || { echo "FAIL: missing fence start"; exit 1; }
rg -n -F 'cd "$(git rev-parse --show-toplevel)"' scripts/release/evidence_reply_pack.sh >/dev/null || { echo "FAIL: missing cd line"; exit 1; }
rg -n -F 'bash \"${EVIDENCE_SCRIPT}\"; echo \"exit=\$?\"' scripts/release/evidence_reply_pack.sh >/dev/null || { echo "FAIL: missing bash line"; exit 1; }
rg -n -F 'exit=${code}' scripts/release/evidence_reply_pack.sh >/dev/null || { echo "FAIL: missing exit line"; exit 1; }
rg -n '```' scripts/release/evidence_reply_pack.sh >/dev/null || { echo "FAIL: missing fence end"; exit 1; }
echo "OK: static checks"

echo
echo "=== EVD-3 dynamic smoke (structure must print even if wrapped script fails) ==="
set +e
out="$(bash scripts/release/evidence_reply_pack.sh scripts/release/freeze_task.sh TEST-TASK \"smoke\" 2>&1)"
code=$?
set -e

echo "$out" | rg -n "\\[TaskID:" >/dev/null || { echo "FAIL: missing TaskID line"; exit 1; }
echo "$out" | rg -n "=== Evidence \\(Script-Only\\) ===" >/dev/null || { echo "FAIL: missing evidence header"; exit 1; }
echo "$out" | rg -n "=== Script Stdout \\(verbatim\\) ===" >/dev/null || { echo "FAIL: missing stdout header"; exit 1; }
echo "$out" | rg -n '```bash' >/dev/null || { echo "FAIL: missing fence start"; exit 1; }
echo "$out" | rg -n "exit=" >/dev/null || { echo "FAIL: missing exit line"; exit 1; }
echo "$out" | rg -n '```' >/dev/null || { echo "FAIL: missing fence end"; exit 1; }

echo "OK: smoke printed full structure (wrapped_exit=${code})"
echo
echo "PASS"
exit 0
