#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== NS-P0-MINIMAL-SCOPE-GUARD-v1 | RUN_ALL ==="

BASE_REF="${GUARD_BASE_REF:-main}"
BASE="$(git merge-base HEAD "$BASE_REF")"

ALLOWLIST=(
  "backend/app/api/routers/llm_config.py"
  "backend/app/api/routers/worldbook_engine.py"
  "backend/app/api/writingdesk_snapshot_api_v1.py"
  "backend/tests/api/test_p0_contract_guards.py"
  "deploy/Dockerfile"
  "docs/runbooks/novelsys_memory_contract/README.md"
  "docs/runbooks/novelsys_memory_contract/construction_charter_v1.json"
  "docs/runbooks/novelsys_memory_contract/decision_log_v1.jsonl"
  "docs/runbooks/novelsys_memory_contract/evidence/drift_check_v1_report.json"
  "docs/runbooks/novelsys_memory_contract/evidence/drift_check_v1_stdout.log"
  "docs/runbooks/novelsys_memory_contract/evidence/drift_check_v2_report.json"
  "docs/runbooks/novelsys_memory_contract/evidence/llm_config_live.json"
  "docs/runbooks/novelsys_memory_contract/evidence/llm_config_live_after_rebuild_v2.json"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_1_worldbook_context_evidence.md"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_2_llm_config_evidence.md"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_3_writingdesk_evidence.md"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_4_prompt_library_evidence.md"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_backend_contract_pytest.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_container_hotpatch.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_docker_rebuild.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_docker_rebuild_after_fix.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_docker_rebuild_network_switch_v1.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_frontend_build_only.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_frontend_builder_nocache_probe_v1.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_frontend_typecheck.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_frontend_unit.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_live_api_checks.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_live_api_checks_after_rebuild_v2.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_live_page_checks_after_rebuild_v2.log"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_live_smoke_review_v1.md"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_live_smoke_review_v2.md"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_npm_error_scan_v1.json"
  "docs/runbooks/novelsys_memory_contract/evidence/p0_rebuild_network_switch_receipt_v1.json"
  "docs/runbooks/novelsys_memory_contract/evidence/prompt_modules_live.json"
  "docs/runbooks/novelsys_memory_contract/evidence/prompt_modules_live_after_rebuild_v2.json"
  "docs/runbooks/novelsys_memory_contract/evidence/worldbook_context_live.json"
  "docs/runbooks/novelsys_memory_contract/evidence/worldbook_context_live_after_rebuild_v2.json"
  "docs/runbooks/novelsys_memory_contract/evidence/writingdesk_snapshots_live.json"
  "docs/runbooks/novelsys_memory_contract/evidence/writingdesk_snapshots_live_after_rebuild_v2.json"
  "docs/runbooks/novelsys_memory_contract/openmemory_status_v1.json"
  "frontend/src/api/openclawAssistant.ts"
  "frontend/src/api/promptModules.ts"
  "frontend/src/api/writingdeskSnapshots.ts"
  "frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue"
  "frontend/src/stores/promptModules.ts"
  "frontend/src/views/PromptLibraryView.vue"
  "frontend/tests/unit/promptModules.spec.ts"
  "scripts/tools/drift_check_v1.py"
  "scripts/guards/ns_p0_minimal_scope_guard_v1_run_all.sh"
)

CHANGED=()
while IFS= read -r line; do
  [[ -z "$line" ]] && continue
  CHANGED+=("$line")
done < <(
  {
    git diff --name-only "$BASE"..HEAD
    git diff --name-only --cached
    git diff --name-only
  } | sed /^$/d | sort -u
)

if [[ ${#CHANGED[@]} -eq 0 ]]; then
  echo "FAIL: no candidate changes detected"
  exit 1
fi

for f in "${CHANGED[@]}"; do
  ok=0
  for allow in "${ALLOWLIST[@]}"; do
    if [[ "$f" == "$allow" ]]; then
      ok=1
      break
    fi
  done
  if [[ "$ok" -ne 1 ]]; then
    echo "FAIL: out-of-scope change detected: $f"
    exit 1
  fi
  echo "OK: in-scope $f"
done

echo "PASS"
