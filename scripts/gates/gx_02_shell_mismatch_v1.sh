#!/usr/bin/env bash
set -euo pipefail
source scripts/gates/_gx_lib_v1.sh
must_on_main_and_clean

# Require bash to exist and be runnable
if ! command -v bash >/dev/null 2>&1; then
  emit4 "GX-02" "Human(Environment)" "Install/restore bash; ensure guards run under bash" "EnvFix"
  exit 1
fi

# Detect if current shell is not bash (informational; not always fatal)
curr="$(ps -p $$ -o comm= 2>/dev/null || true)"
if [[ "${curr}" != *bash* ]]; then
  # Not fatal by itself; but signals risk. We treat as GX only if any guard is likely bash-specific.
  # Heuristic: if any scripts/guards/*.sh lacks a bash shebang, flag.
  bad=0
  while IFS= read -r f; do
    [[ -z "$f" ]] && continue
    head1="$(head -n 1 "$f" 2>/dev/null || true)"
    if [[ "$head1" != "#!/usr/bin/env bash" && "$head1" != "#!/bin/bash" ]]; then
      bad=1
      break
    fi
  done < <(find scripts/guards -maxdepth 1 -type f -name "*.sh" 2>/dev/null | sort || true)

  if [[ $bad -ne 0 ]]; then
    emit4 "GX-02" "Builder+Human(Environment)" "Make guard shebang bash-only and avoid bashisms (mapfile); rerun" "ToolingFix"
    exit 1
  fi
fi

echo "OK: shell/basics look compatible"
exit 0
