#!/usr/bin/env bash
set -euo pipefail

TASK_ID="${TASK_ID:-}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

fail() {
  echo "RESULT=FAIL reason=$1"
  exit 1
}

pass() {
  echo "RESULT=PASS task_id=${TASK_ID}"
}

require_file() {
  local path="$1"
  [ -s "$path" ] || fail "missing_file:${path}"
}

require_grep() {
  local pat="$1"
  local path="$2"
  grep -q "$pat" "$path" || fail "missing_pattern:${pat}:${path}"
}

case "$TASK_ID" in
  NS-CORRECTIVE-STORY-002-SPEC-v1)
    require_file docs/arch/ns_corrective_story_rollout_v1.md
    require_file docs/arch/ns_corrective_story_002_v1.md
    require_file docs/qa/ns_corrective_story_rollout_v1_test_matrix.md
    require_file docs/qa/ns_corrective_story_rollout_v1_reason_codes.md
    require_grep 'LOCK-004' docs/arch/ns_corrective_story_rollout_v1.md
    require_grep 'chapters 1-3 are consumed from approved pilot artifacts' docs/arch/ns_corrective_story_002_v1.md
    require_grep 'Do not overwrite pilot outputs' docs/arch/ns_corrective_story_002_v1.md
    pass
    ;;
  NS-ROLLOUT-QA-001-SPEC-v1)
    require_file docs/arch/ns_corrective_story_rollout_v1.md
    require_file docs/qa/ns_rollout_qa_001_v1.md
    require_file docs/qa/ns_corrective_story_rollout_v1_test_matrix.md
    require_file docs/qa/ns_corrective_story_rollout_v1_reason_codes.md
    require_grep 'cutover_status' docs/qa/ns_rollout_qa_001_v1.md
    require_grep 'RH-STAB-001' docs/qa/ns_rollout_qa_001_v1.md
    require_grep 'AT-ROLLOUT-003' docs/qa/ns_corrective_story_rollout_v1_test_matrix.md
    pass
    ;;
  NS-CORRECTIVE-STORY-001-SPEC-v1)
    require_file docs/arch/ns_combined_corrective_wave_v2.md
    require_file docs/arch/ns_corrective_story_001_v1.md
    require_file docs/contract/ns_combined_corrective_wave_v2_migration_matrix_v1.md
    require_file docs/qa/ns_combined_corrective_wave_v2_test_matrix.md
    require_grep 'LOCK-003' docs/arch/ns_combined_corrective_wave_v2.md
    require_grep 'chapters 1-3 pilot rewrite only' docs/arch/ns_corrective_story_001_v1.md
    require_grep 'selected_route' docs/arch/ns_corrective_story_001_v1.md
    pass
    ;;
  NS-ENGINELAB-001-SPEC-v1)
    require_file docs/arch/ns_enginelab_stage_mapping_v1.md
    require_grep '`V0`' docs/arch/ns_enginelab_stage_mapping_v1.md
    require_grep '`V4`' docs/arch/ns_enginelab_stage_mapping_v1.md
    require_grep 'proposal-only' docs/arch/ns_enginelab_stage_mapping_v1.md
    require_grep 'M14 -> M6 verdict -> M5/M16 acceptance -> M11 governed writeback' docs/arch/ns_enginelab_stage_mapping_v1.md
    pass
    ;;
  NS-VOICE-001-SPEC-v1)
    require_file docs/contract/ns_voice_registry_freeze_v1.md
    require_grep '`voice_registry_version`' docs/contract/ns_voice_registry_freeze_v1.md
    require_grep '`characters`' docs/contract/ns_voice_registry_freeze_v1.md
    require_grep 'forbidden_decision_patterns' docs/contract/ns_voice_registry_freeze_v1.md
    pass
    ;;
  NS-EVAL-001-SPEC-v1)
    require_file docs/qa/ns_corrective_eval_bundle_v1.md
    require_grep 'meta_leak_count' docs/qa/ns_corrective_eval_bundle_v1.md
    require_grep 'route_beat_realization_score' docs/qa/ns_corrective_eval_bundle_v1.md
    require_grep 'reader_pull_score' docs/qa/ns_corrective_eval_bundle_v1.md
    pass
    ;;
  NS-SCHEMA-NORMALIZE-001-IMPL-v1)
    require_file scripts/tools/combined_corrective_contracts_v1_common.py
    require_file scripts/tools/run_ns_schema_normalize_v1.py
    require_file backend/tests/test_combined_corrective_schema_normalize_v1.py
    .venv/bin/python -m py_compile \
      scripts/tools/combined_corrective_contracts_v1_common.py \
      scripts/tools/run_ns_schema_normalize_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_schema_normalize_v1.py >/tmp/ns_schema_normalize001_guard.out
    require_file artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/voice_registry_normalized_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/mission_story_artifact_v5_normalized_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/mission_artifact_truth_report_v2_normalized_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/ui_human_packet_v5_normalized_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/openclaw_prompt_governance_review_packet_v2_normalized_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/fullchain_validation_board_v3_normalized_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/contract_normalization_report_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/contract_normalization_report_v1.md
    require_file artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/retention_receipt_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/contract_normalization_receipt_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/contract_normalization_receipt_v1.md
    require_file artifacts/governance/combined_corrective_wave_v2/migration_matrix_v1.json
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_combined_corrective_schema_normalize_v1.py \
      >/tmp/ns_schema_normalize001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

story = json.loads(Path('artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/mission_story_artifact_v5_normalized_v1.json').read_text())
truth = json.loads(Path('artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/mission_artifact_truth_report_v2_normalized_v1.json').read_text())
ui = json.loads(Path('artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/ui_human_packet_v5_normalized_v1.json').read_text())
prompt = json.loads(Path('artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/openclaw_prompt_governance_review_packet_v2_normalized_v1.json').read_text())
voice = json.loads(Path('artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/voice_registry_normalized_v1.json').read_text())
retention = json.loads(Path('artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/retention_receipt_v1.json').read_text())
report = json.loads(Path('artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/contract_normalization_report_v1.json').read_text())

required_story = {
    'engine_version',
    'voice_registry_version',
    'host_lock_status',
    'engine_authority_sentinel_status',
    'narrative_authority_sentinel_status',
    'durable_retention_status',
}
missing_story = sorted(required_story - set(story))
if missing_story:
    raise SystemExit(f'missing_story_fields:{missing_story}')
if truth.get('final_verdict') != 'PASS':
    raise SystemExit('truth_final_verdict_not_pass')
required_ui = {
    'engine_id',
    'engine_version',
    'selected_branch_id',
    'chapter_obligation_ids',
    'scene_obligation_ids',
    'prompt_verdict_ids',
    'voice_registry_version',
}
missing_ui = sorted(required_ui - set(ui))
if missing_ui:
    raise SystemExit(f'missing_ui_fields:{missing_ui}')
if 'voice_registry_version' not in voice or 'characters' not in voice:
    raise SystemExit('voice_registry_not_normalized')
if not prompt.get('prompts_used') or not prompt.get('family_reviews'):
    raise SystemExit('prompt_governance_not_normalized')
if report.get('status') != 'PASS':
    raise SystemExit('contract_normalization_report_not_pass')
if retention.get('durable_output_status') != 'PASS':
    raise SystemExit('retention_not_pass')
if retention.get('no_overwrite_check', {}).get('passed') is not True:
    raise SystemExit('overwrite_check_failed')
PY2
    pass
    ;;
  QA-NS-CONTRACT-RECERT-001-IMPL-v1)
    require_file scripts/tools/combined_corrective_contracts_v1_common.py
    require_file scripts/tools/run_ns_contract_recert_v1.py
    require_file backend/tests/test_combined_corrective_contract_recert_v1.py
    require_file artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/contract_normalization_report_v1.json
    .venv/bin/python -m py_compile \
      scripts/tools/combined_corrective_contracts_v1_common.py \
      scripts/tools/run_ns_contract_recert_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_contract_recert_v1.py >/tmp/qa_ns_contract_recert001_guard.out
    require_file artifacts/governance/combined_corrective_wave_v2/contract_recert_v1/contract_recert_report_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/contract_recert_v1/contract_recert_report_v1.md
    require_file artifacts/governance/combined_corrective_wave_v2/contract_recert_report_v1.json
    require_file artifacts/governance/combined_corrective_wave_v2/contract_recert_report_v1.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_combined_corrective_contract_recert_v1.py \
      >/tmp/qa_ns_contract_recert001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

report = json.loads(Path('artifacts/governance/combined_corrective_wave_v2/contract_recert_v1/contract_recert_report_v1.json').read_text())
if report.get('status') != 'PASS':
    raise SystemExit('contract_recert_not_pass')
if report.get('reason_codes') != []:
    raise SystemExit(f"unexpected_reason_codes:{report.get('reason_codes')}")
if report.get('board_consumer_ready_status') != 'PASS':
    raise SystemExit('board_consumer_not_ready')
if report.get('seal_consumer_ready_status') != 'PASS':
    raise SystemExit('seal_consumer_not_ready')
PY2
    pass
    ;;
  NS-STORY-CORRECTIVE-001-IMPL-v1)
    require_file scripts/tools/combined_corrective_story_v1_common.py
    require_file scripts/tools/run_ns_story_corrective_v1.py
    require_file backend/tests/test_ns_story_corrective_v1.py
    require_file artifacts/governance/combined_corrective_wave_v2/contract_recert_report_v1.json
    .venv/bin/python -m py_compile \
      scripts/tools/combined_corrective_story_v1_common.py \
      scripts/tools/run_ns_story_corrective_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_story_corrective_v1.py >/tmp/ns_story_corrective001_guard.out
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/meta_leak_report_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/meta_leak_report_v1.md
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/chapter_repetition_report_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/chapter_repetition_report_v1.md
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/rewrite_strategy_packet_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/chapter_1_rewrite_scene_based_v1.md
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/chapter_2_rewrite_scene_based_v1.md
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/chapter_3_rewrite_scene_based_v1.md
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/before_after_delta_review_v1.md
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/corrective_execution_summary_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/retention_receipt_v1.json
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_story_corrective_v1.py \
      >/tmp/ns_story_corrective001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

summary = json.loads(Path('artifacts/e2e_longform_mission_v5_corrective_pilot_v1/corrective_execution_summary_v1.json').read_text())
retention = json.loads(Path('artifacts/e2e_longform_mission_v5_corrective_pilot_v1/retention_receipt_v1.json').read_text())
strategy = json.loads(Path('artifacts/e2e_longform_mission_v5_corrective_pilot_v1/rewrite_strategy_packet_v1.json').read_text())
if summary.get('leak_count_after') != 0:
    raise SystemExit('pilot_leak_count_after_not_zero')
if summary.get('chapters_rewritten') != ['ch-01', 'ch-02', 'ch-03']:
    raise SystemExit('pilot_chapters_rewritten_mismatch')
if retention.get('durable_output_status') != 'PASS':
    raise SystemExit('pilot_retention_not_pass')
if retention.get('no_overwrite_check', {}).get('passed') is not True:
    raise SystemExit('pilot_overwrite_check_failed')
if [row['chapter_id'] for row in strategy.get('chapters', [])] != ['ch-01', 'ch-02', 'ch-03']:
    raise SystemExit('pilot_strategy_chapter_ids_mismatch')
PY2
    pass
    ;;
  NS-NARRATIVEUX-003-IMPL-v1)
    require_file scripts/tools/combined_corrective_story_v1_common.py
    require_file scripts/tools/run_ns_narrativeux_corrective_v1.py
    require_file backend/tests/test_ns_narrativeux_corrective_v1.py
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/corrective_execution_summary_v1.json
    .venv/bin/python -m py_compile \
      scripts/tools/combined_corrective_story_v1_common.py \
      scripts/tools/run_ns_narrativeux_corrective_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_narrativeux_corrective_v1.py >/tmp/ns_narrativeux003_guard.out
    require_file artifacts/qa/narrative_ux_corrective_v1/ui_human_packet_v5_corrective_v1.json
    require_file artifacts/qa/narrative_ux_corrective_v1/ui_human_packet_v5_corrective_v1.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_narrativeux_corrective_v1.py \
      >/tmp/ns_narrativeux003_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

packet = json.loads(Path('artifacts/qa/narrative_ux_corrective_v1/ui_human_packet_v5_corrective_v1.json').read_text())
if packet.get('status') != 'PASS':
    raise SystemExit('narrativeux_packet_not_pass')
if packet.get('cross_surface_id_status') != 'PASS':
    raise SystemExit('narrativeux_cross_surface_not_pass')
required = {
    'engine_id',
    'engine_version',
    'selected_branch_id',
    'chapter_obligation_ids',
    'scene_obligation_ids',
    'prompt_verdict_ids',
    'voice_registry_version',
}
missing = sorted(required - set(packet))
if missing:
    raise SystemExit(f'narrativeux_missing_fields:{missing}')
PY2
    pass
    ;;
  QA-NS-CORRECTIVE-PILOT-001-IMPL-v1)
    require_file scripts/tools/combined_corrective_story_v1_common.py
    require_file scripts/tools/run_ns_corrective_pilot_qa_v1.py
    require_file backend/tests/test_ns_corrective_pilot_qa_v1.py
    require_file artifacts/qa/narrative_ux_corrective_v1/ui_human_packet_v5_corrective_v1.json
    .venv/bin/python -m py_compile \
      scripts/tools/combined_corrective_story_v1_common.py \
      scripts/tools/run_ns_corrective_pilot_qa_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_corrective_pilot_qa_v1.py >/tmp/qa_ns_corrective_pilot001_guard.out
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/qa/corrective_pilot_review_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/qa/corrective_pilot_review_v1.md
    require_file /Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_corrective_pilot_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_corrective_pilot_v1.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_corrective_pilot_qa_v1.py \
      >/tmp/qa_ns_corrective_pilot001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

review = json.loads(Path('artifacts/e2e_longform_mission_v5_corrective_pilot_v1/qa/corrective_pilot_review_v1.json').read_text())
board = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_corrective_pilot_v1.json').read_text())
if review.get('status') != 'PASS':
    raise SystemExit('corrective_pilot_review_not_pass')
if review.get('reason_codes') != []:
    raise SystemExit(f"corrective_pilot_reason_codes_present:{review.get('reason_codes')}")
if board.get('overall_status') != 'PASS':
    raise SystemExit('corrective_pilot_board_not_pass')
if board.get('pilot_rollout_authorized') is not True:
    raise SystemExit('pilot_rollout_not_authorized')
PY2
    pass
    ;;
  NS-ARCH-002-SPEC-v1)
    require_file docs/arch/novel_system_vnext_builder_freeze_v1.md
    require_file docs/qa/novel_system_vnext_test_matrix_v1.md
    require_file docs/global_progress_ssot_v2_0.md
    require_grep 'M13' docs/arch/novel_system_vnext_builder_freeze_v1.md
    require_grep 'Narrative UX Truth' docs/qa/novel_system_vnext_test_matrix_v1.md
    require_grep 'supersedes `docs/global_progress_ssot_v1_1.md`' docs/global_progress_ssot_v2_0.md
    pass
    ;;
  NS-MIGRATION-002-SPEC-v1)
    require_file docs/arch/novel_system_vnext_migration_v1.md
    require_grep 'base_overlay' docs/arch/novel_system_vnext_migration_v1.md
    require_grep 'engine_id' docs/arch/novel_system_vnext_migration_v1.md
    require_grep 'M16A' docs/arch/novel_system_vnext_migration_v1.md
    require_grep 'prompt_review' docs/arch/novel_system_vnext_migration_v1.md
    pass
    ;;
  OC-LISA-003-SPEC-v1)
    require_file docs/arch/openclaw_lisa_prompt_v3.md
    require_grep '`research`' docs/arch/openclaw_lisa_prompt_v3.md
    require_grep '`prompt_review`' docs/arch/openclaw_lisa_prompt_v3.md
    require_grep 'Novel System UX aliases' docs/arch/openclaw_lisa_prompt_v3.md
    require_grep 'provider_adapter_id' docs/arch/openclaw_lisa_prompt_v3.md
    pass
    ;;
  NS-DASH-003-IMPL-v1)
    require_file frontend/src/views/MainDashboardView.vue
    require_file scripts/tools/validate_dashboard_journey_surface_v1.py
    require_file frontend/tests/unit/dashboardJourneyControl.spec.ts
    .venv/bin/python -m py_compile scripts/tools/validate_dashboard_journey_surface_v1.py
    .venv/bin/python scripts/tools/validate_dashboard_journey_surface_v1.py >/tmp/ns_dash003_guard.out
    (cd frontend && npm exec vitest run tests/unit/dashboardJourneyControl.spec.ts >/tmp/ns_dash003_vitest.out)
    require_file artifacts/qa/dashboard_journey_surface_v1/dashboard_journey_surface_v1.json
    require_file artifacts/qa/dashboard_journey_surface_v1/dashboard_journey_surface_v1.md
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

report = json.loads(Path('artifacts/qa/dashboard_journey_surface_v1/dashboard_journey_surface_v1.json').read_text())
if report.get('status') != 'PASS':
    raise SystemExit('dashboard_surface_not_pass')
if report.get('primary_entry_count') != 5:
    raise SystemExit('dashboard_primary_entry_count_mismatch')
if report.get('secondary_entry_count') != 4:
    raise SystemExit('dashboard_secondary_entry_count_mismatch')
PY2
    pass
    ;;
  NS-UI-INVENTORY-001-IMPL-v1)
    .venv/bin/python scripts/tools/generate_full_ui_inventory_v1.py >/tmp/ns_ui_inventory_guard.out
    require_file artifacts/qa/full_ui_allbuttons_v1/ui_inventory_v1.json
    require_file artifacts/qa/full_ui_allbuttons_v1/ui_inventory_v1.md
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

report = json.loads(Path('artifacts/qa/full_ui_allbuttons_v1/ui_inventory_v1.json').read_text())
required = {
    'dashboard',
    'inspiration',
    'outline',
    'prompt_studio',
    'fusion',
    'writingdesk',
    'longform',
    'lisa',
    'admin',
    'debug',
    'trace',
    'diagnostic',
}
surface_ids = {surface['surface_id'] for surface in report['surfaces']}
missing = sorted(required - surface_ids)
if missing:
    raise SystemExit(f'missing_surfaces:{missing}')
if report['required_surface_count'] != len(required):
    raise SystemExit('unexpected_required_surface_count')
PY2
    pass
    ;;
  QA-GOV-MACA-LOCK-001-IMPL-v1)
    require_file .novel_system_authority/ENGINE_AUTHORITY_SENTINEL.json
    require_file .novel_system_authority/NARRATIVE_AUTHORITY_SENTINEL.json
    require_file scripts/tools/run_maca_lock_recert_v1.py
    .venv/bin/python -m py_compile scripts/tools/run_maca_lock_recert_v1.py
    .venv/bin/python scripts/tools/run_maca_lock_recert_v1.py >/tmp/qa_gov_maca_lock_guard.out
    require_file artifacts/governance/hostlock_v2/maca_lock_recert_v1.json
    require_file artifacts/governance/hostlock_v2/maca_lock_recert_v1.md
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

report = json.loads(Path('artifacts/governance/hostlock_v2/maca_lock_recert_v1.json').read_text())
if not report.get('all_pass'):
    raise SystemExit('maca_lock_recert_not_pass')
PY2
    pass
    ;;
  GOV-HOSTLOCK-002-IMPL-v1)
    require_file .novel_system_authority/ENGINE_AUTHORITY_SENTINEL.json
    require_file .novel_system_authority/NARRATIVE_AUTHORITY_SENTINEL.json
    require_file docs/contract/maca_authority_sentinels_v1.md
    .venv/bin/python scripts/tools/generate_full_ui_inventory_v1.py >/tmp/ns_ui_inventory_for_hostlock.out
    .venv/bin/python scripts/tools/assert_maca_authority_sentinels_v1.py \
      --final-output-path /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts/qa/full_ui_allbuttons_v1/ui_inventory_v1.json \
      >/tmp/ns_hostlock_guard.out
    require_file artifacts/governance/hostlock_v2/authority_receipt_v1.json
    require_file artifacts/governance/hostlock_v2/authority_receipt_v1.md
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

report = json.loads(Path('artifacts/governance/hostlock_v2/authority_receipt_v1.json').read_text())
if not report.get('overall_ok'):
    raise SystemExit('authority_receipt_not_ok')
PY2
    pass
    ;;
  NS-ENGINE-002-IMPL-v1)
    require_file docs/contract/novel_engine_registry_v1.md
    require_file docs/contract/voice_registry_v1.md
    require_file task_registry/novel_engine_registry_v1.json
    require_file task_registry/voice_registry_v1.json
    require_file scripts/tools/validate_vnext_engine_registry_v1.py
    require_file backend/tests/test_vnext_engine_registry_v1.py
    .venv/bin/python -m py_compile scripts/tools/validate_vnext_engine_registry_v1.py
    .venv/bin/python scripts/tools/validate_vnext_engine_registry_v1.py >/tmp/ns_engine002_guard.out
    require_file artifacts/governance/engine_registry_v1/engine_registry_receipt_v1.json
    require_file artifacts/governance/engine_registry_v1/engine_registry_receipt_v1.md
    .venv/bin/python -m pytest -q --no-cov -o addopts= backend/tests/test_vnext_engine_registry_v1.py >/tmp/ns_engine002_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

report = json.loads(Path('artifacts/governance/engine_registry_v1/engine_registry_receipt_v1.json').read_text())
if report.get('status') != 'PASS':
    raise SystemExit('engine_registry_receipt_not_pass')
if report.get('engine_count') != 4:
    raise SystemExit('engine_count_mismatch')
if report.get('voice_count') != 3:
    raise SystemExit('voice_count_mismatch')
PY2
    pass
    ;;
  OC-PANEL-003-IMPL-v1)
    require_file backend/app/schemas/openclaw_assistant.py
    require_file backend/app/services/openclaw_assistant_service.py
    require_file frontend/src/api/openclawAssistant.ts
    require_file frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue
    require_file docs/contract/openclaw_assistant_request_v1.json
    require_file docs/contract/openclaw_assistant_response_v1.json
    require_file scripts/tools/validate_openclaw_panel_contract_v1.py
    require_file frontend/tests/unit/openclawAssistantPanel.spec.ts
    require_file backend/tests/services/test_openclaw_assistant_service_v1.py
    require_file backend/tests/api/test_openclaw_assistant_api_v1.py
    require_file backend/tests/openclaw/test_assistant_gateway_api_v1.py
    .venv/bin/python -m py_compile scripts/tools/validate_openclaw_panel_contract_v1.py
    .venv/bin/python scripts/tools/validate_openclaw_panel_contract_v1.py >/tmp/oc_panel003_guard.out
    require_file artifacts/qa/openclaw_panel_v3/openclaw_panel_contract_v1.json
    require_file artifacts/qa/openclaw_panel_v3/openclaw_panel_contract_v1.md
    .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/services/test_openclaw_assistant_service_v1.py \
      backend/tests/api/test_openclaw_assistant_api_v1.py \
      backend/tests/openclaw/test_assistant_gateway_api_v1.py \
      >/tmp/oc_panel003_pytest.out
    (cd frontend && npm exec vitest run tests/unit/openclawAssistantPanel.spec.ts >/tmp/oc_panel003_vitest.out)
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

report = json.loads(Path('artifacts/qa/openclaw_panel_v3/openclaw_panel_contract_v1.json').read_text())
if report.get('status') != 'PASS':
    raise SystemExit('openclaw_panel_contract_not_pass')
if report.get('intent_count') != 6:
    raise SystemExit('openclaw_panel_intent_count_mismatch')
PY2
    pass
    ;;
  NS-STORYPIPE-003-IMPL-v1)
    require_file scripts/tools/e2e_longform_mission_v5_common.py
    require_file scripts/tools/run_e2e_longform_mission_v5.py
    require_file backend/tests/test_e2e_longform_mission_v5.py
    .venv/bin/python -m py_compile scripts/tools/e2e_longform_mission_v5_common.py scripts/tools/run_e2e_longform_mission_v5.py
    PYTHONPATH=$PWD .venv/bin/python scripts/tools/run_e2e_longform_mission_v5.py >/tmp/ns_storypipe003_guard.out
    require_file artifacts/e2e_longform_mission_v5/story/mission_story_artifact_v5.json
    require_file artifacts/e2e_longform_mission_v5/story/short_story_output_v5.md
    require_file artifacts/e2e_longform_mission_v5/review/mission_publishability_review_v5.json
    require_file artifacts/e2e_longform_mission_v5/review/mission_artifact_truth_report_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/e2e_longform_mission_board_v5.json
    PYTHONPATH=$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= backend/tests/test_e2e_longform_mission_v5.py >/tmp/ns_storypipe003_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path
story = json.loads(Path('artifacts/e2e_longform_mission_v5/story/mission_story_artifact_v5.json').read_text())
review = json.loads(Path('artifacts/e2e_longform_mission_v5/review/mission_publishability_review_v5.json').read_text())
truth = json.loads(Path('artifacts/e2e_longform_mission_v5/review/mission_artifact_truth_report_v2.json').read_text())
if story.get('chapter_count') != 15:
    raise SystemExit('chapter_count_mismatch')
if len(set(story.get('chapter_functions', []))) != 15:
    raise SystemExit('chapter_function_diversity_mismatch')
if not (15000 <= story.get('word_count', 0) <= 16000):
    raise SystemExit('word_count_out_of_range')
if review.get('final_verdict') != 'PASS':
    raise SystemExit('review_not_pass')
if truth.get('story_structure_truth_status') != 'PASS':
    raise SystemExit('story_structure_truth_not_pass')
PY2
    pass
    ;;
  OC-GOV-003-IMPL-v1)
    require_file scripts/tools/validate_openclaw_prompt_governance_v2.py
    require_file backend/tests/test_openclaw_prompt_governance_v2.py
    .venv/bin/python -m py_compile scripts/tools/validate_openclaw_prompt_governance_v2.py
    PYTHONPATH=$PWD .venv/bin/python scripts/tools/validate_openclaw_prompt_governance_v2.py >/tmp/oc_gov003_guard.out
    require_file artifacts/qa/openclaw_prompt_governance_v2/openclaw_prompt_governance_review_packet_v2.json
    require_file artifacts/qa/openclaw_prompt_governance_v2/openclaw_prompt_governance_review_packet_v2.md
    PYTHONPATH=$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= backend/tests/test_openclaw_prompt_governance_v2.py >/tmp/oc_gov003_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path
packet = json.loads(Path('artifacts/qa/openclaw_prompt_governance_v2/openclaw_prompt_governance_review_packet_v2.json').read_text())
if packet.get('final_verdict') != 'PASS':
    raise SystemExit('final_verdict_not_pass')
if packet.get('reviewed_prompt_family_count') != 8:
    raise SystemExit('reviewed_prompt_family_count_mismatch')
if packet.get('node_coverage_status') != 'PASS':
    raise SystemExit('node_coverage_status_not_pass')
PY2
    pass
    ;;
  NS-QUALITY-003-IMPL-v1)
    require_file scripts/tools/build_chatgpt_review_packet_v1.py
    require_file backend/tests/test_chatgpt_review_packet_v1.py
    PYTHONPATH=$PWD .venv/bin/python -m py_compile scripts/tools/build_chatgpt_review_packet_v1.py
    PYTHONPATH=$PWD .venv/bin/python scripts/tools/build_chatgpt_review_packet_v1.py >/tmp/ns_quality003_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_v3.json
    require_file /Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_v3.md
    PYTHONPATH=$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= backend/tests/test_chatgpt_review_packet_v1.py >/tmp/ns_quality003_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path
board = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_v3.json').read_text())
if board.get('schema') != 'fullchain_validation_board_v3':
    raise SystemExit('board_schema_mismatch')
if board.get('content_truth', {}).get('status') != 'PASS':
    raise SystemExit('content_truth_not_pass')
if board.get('product_flow_truth', {}).get('status') != 'PASS':
    raise SystemExit('product_flow_truth_not_pass')
PY2
    pass
    ;;
  NS-CHATGPT-PACK-001-IMPL-v1)
    require_file scripts/tools/build_chatgpt_review_packet_v1.py
    require_file backend/tests/test_chatgpt_review_packet_v1.py
    PYTHONPATH=$PWD .venv/bin/python -m py_compile scripts/tools/build_chatgpt_review_packet_v1.py
    PYTHONPATH=$PWD .venv/bin/python scripts/tools/build_chatgpt_review_packet_v1.py >/tmp/ns_chatgpt_pack_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_v1.md
    require_file /Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_v3.json
    PYTHONPATH=$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= backend/tests/test_chatgpt_review_packet_v1.py >/tmp/ns_chatgpt_pack_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path
packet = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_v1.json').read_text())
if packet.get('schema') != 'chatgpt_review_packet_v1':
    raise SystemExit('packet_schema_mismatch')
if len(packet.get('artifact_index', [])) < 10:
    raise SystemExit('artifact_index_too_small')
if len(packet.get('review_questions', [])) < 6:
    raise SystemExit('review_questions_too_small')
PY2
    pass
    ;;
  QA-NS-FULLCHAIN-ALLBUTTONS-001-IMPL-v1)
    require_file scripts/tools/run_full_ui_allbuttons_v1.py
    require_file backend/tests/test_full_ui_allbuttons_v1.py
    PYTHONPATH=$PWD .venv/bin/python -m py_compile scripts/tools/run_full_ui_allbuttons_v1.py
    PYTHONPATH=$PWD .venv/bin/python scripts/tools/run_full_ui_allbuttons_v1.py --scope full >/tmp/qa_ns_fullchain_allbuttons_guard.out
    require_file artifacts/qa/full_ui_allbuttons_v1/ui_human_packet_v5.json
    require_file artifacts/qa/full_ui_allbuttons_v1/ui_human_packet_v5.md
    PYTHONPATH=$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= backend/tests/test_full_ui_allbuttons_v1.py >/tmp/qa_ns_fullchain_allbuttons_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path
packet = json.loads(Path('artifacts/qa/full_ui_allbuttons_v1/ui_human_packet_v5.json').read_text())
if packet.get('schema') != 'ui_human_packet_v5':
    raise SystemExit('ui_packet_schema_mismatch')
if packet.get('status') != 'PASS':
    raise SystemExit('ui_packet_not_pass')
if packet.get('dashboard_navigation_status') != 'PASS':
    raise SystemExit('dashboard_navigation_not_pass')
if packet.get('surface_count', 0) < 12:
    raise SystemExit('surface_count_too_small')
PY2
    pass
    ;;
  QA-NS-STORY-15000-001-IMPL-v1)
    require_file scripts/tools/run_e2e_longform_mission_v5.py
    require_file backend/tests/test_e2e_longform_mission_v5.py
    PYTHONPATH=$PWD .venv/bin/python -m py_compile scripts/tools/e2e_longform_mission_v5_common.py scripts/tools/run_e2e_longform_mission_v5.py
    PYTHONPATH=$PWD .venv/bin/python scripts/tools/run_e2e_longform_mission_v5.py >/tmp/qa_ns_story_15000_guard.out
    require_file artifacts/e2e_longform_mission_v5/story/mission_story_artifact_v5.json
    require_file artifacts/e2e_longform_mission_v5/story/short_story_output_v5.md
    require_file artifacts/e2e_longform_mission_v5/review/mission_publishability_review_v5.json
    require_file artifacts/e2e_longform_mission_v5/review/mission_artifact_truth_report_v2.json
    require_file artifacts/e2e_longform_mission_v5/prompts/all_prompts_used_manifest_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/e2e_longform_mission_board_v5.json
    PYTHONPATH=$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= backend/tests/test_e2e_longform_mission_v5.py >/tmp/qa_ns_story_15000_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path
story = json.loads(Path('artifacts/e2e_longform_mission_v5/story/mission_story_artifact_v5.json').read_text())
review = json.loads(Path('artifacts/e2e_longform_mission_v5/review/mission_publishability_review_v5.json').read_text())
truth = json.loads(Path('artifacts/e2e_longform_mission_v5/review/mission_artifact_truth_report_v2.json').read_text())
if story.get('chapter_count') != 15:
    raise SystemExit('chapter_count_mismatch')
if len(set(story.get('chapter_functions', []))) != 15:
    raise SystemExit('chapter_function_diversity_mismatch')
if not (15000 <= story.get('word_count', 0) <= 16000):
    raise SystemExit('word_count_out_of_range')
if review.get('final_verdict') != 'PASS':
    raise SystemExit('review_not_pass')
if truth.get('story_structure_truth_status') != 'PASS':
    raise SystemExit('story_structure_truth_not_pass')
PY2
    pass
    ;;
  OC-ZEROTOKEN-001-IMPL-v1)
    require_file scripts/tools/validate_zero_token_adapter_v1.py
    require_file backend/tests/test_zero_token_adapter_v1.py
    PYTHONPATH=$PWD .venv/bin/python -m py_compile scripts/tools/validate_zero_token_adapter_v1.py
    PYTHONPATH=$PWD .venv/bin/python scripts/tools/validate_zero_token_adapter_v1.py >/tmp/oc_zerotoken_guard.out
    require_file artifacts/qa/zero_token_adapter_v1/zero_token_adapter_contract_v1.json
    require_file artifacts/qa/zero_token_adapter_v1/zero_token_adapter_contract_v1.md
    PYTHONPATH=$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= backend/tests/test_zero_token_adapter_v1.py >/tmp/oc_zerotoken_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path
contract = json.loads(Path('artifacts/qa/zero_token_adapter_v1/zero_token_adapter_contract_v1.json').read_text())
if contract.get('schema') != 'zero_token_adapter_contract_v1':
    raise SystemExit('zero_token_schema_mismatch')
if contract.get('status') != 'PASS':
    raise SystemExit('zero_token_contract_not_pass')
if contract.get('fallback_receipt', {}).get('status') != 'READY':
    raise SystemExit('zero_token_fallback_not_ready')
PY2
    pass
    ;;
  QA-OC-LISA-ALLBUTTONS-001-IMPL-v1)
    require_file scripts/tools/run_full_ui_allbuttons_v1.py
    require_file backend/tests/test_full_ui_allbuttons_v1.py
    require_file artifacts/qa/openclaw_prompt_governance_v2/openclaw_prompt_governance_review_packet_v2.json
    require_file artifacts/qa/zero_token_adapter_v1/zero_token_adapter_contract_v1.json
    PYTHONPATH=$PWD .venv/bin/python -m py_compile scripts/tools/run_full_ui_allbuttons_v1.py
    PYTHONPATH=$PWD .venv/bin/python scripts/tools/run_full_ui_allbuttons_v1.py --scope lisa >/tmp/qa_oc_lisa_allbuttons_guard.out
    require_file artifacts/qa/openclaw_lisa_allbuttons_v1/ui_human_packet_v5.json
    require_file artifacts/qa/openclaw_lisa_allbuttons_v1/ui_human_packet_v5.md
    PYTHONPATH=$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= backend/tests/test_full_ui_allbuttons_v1.py >/tmp/qa_oc_lisa_allbuttons_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path
packet = json.loads(Path('artifacts/qa/openclaw_lisa_allbuttons_v1/ui_human_packet_v5.json').read_text())
if packet.get('schema') != 'ui_human_packet_v5':
    raise SystemExit('ui_packet_schema_mismatch')
if packet.get('status') != 'PASS':
    raise SystemExit('lisa_ui_packet_not_pass')
if packet.get('prompt_governance', {}).get('final_verdict') != 'PASS':
    raise SystemExit('lisa_prompt_governance_not_pass')
if packet.get('zero_token_contract', {}).get('status') != 'PASS':
    raise SystemExit('lisa_zero_token_not_pass')
PY2
    pass
    ;;
  NS-STORY-ROLLOUT-002-IMPL-v1)
    require_file scripts/tools/combined_corrective_rollout_v1_common.py
    require_file scripts/tools/run_ns_story_rollout_v1.py
    require_file backend/tests/test_ns_story_rollout_v1.py
    require_file artifacts/e2e_longform_mission_v5_corrective_pilot_v1/qa/corrective_pilot_review_v1.json
    .venv/bin/python -m py_compile \
      scripts/tools/combined_corrective_rollout_v1_common.py \
      scripts/tools/run_ns_story_rollout_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_story_rollout_v1.py >/tmp/ns_story_rollout002_guard.out
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/story/short_story_output_v5_corrective_rollout_v1.md
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/story/mission_story_artifact_v5_corrective_rollout_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/review/mission_publishability_review_v5_corrective_rollout_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/review/mission_artifact_truth_report_v2_corrective_rollout_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/qa/meta_leak_report_rollout_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/qa/chapter_repetition_report_rollout_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/qa/corrective_rollout_summary_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/retention_receipt_v1.json
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_story_rollout_v1.py \
      >/tmp/ns_story_rollout002_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

story = json.loads(Path('artifacts/e2e_longform_mission_v5_corrective_rollout_v1/story/mission_story_artifact_v5_corrective_rollout_v1.json').read_text())
summary = json.loads(Path('artifacts/e2e_longform_mission_v5_corrective_rollout_v1/qa/corrective_rollout_summary_v1.json').read_text())
retention = json.loads(Path('artifacts/e2e_longform_mission_v5_corrective_rollout_v1/retention_receipt_v1.json').read_text())
if story.get('chapter_count') != 15:
    raise SystemExit('rollout_chapter_count_mismatch')
if summary.get('status') != 'PASS':
    raise SystemExit('rollout_summary_not_pass')
if summary.get('v5_no_overwrite_check', {}).get('passed') is not True:
    raise SystemExit('rollout_v5_overwrite_check_failed')
if summary.get('pilot_no_overwrite_check', {}).get('passed') is not True:
    raise SystemExit('rollout_pilot_overwrite_check_failed')
if retention.get('durable_output_status') != 'PASS':
    raise SystemExit('rollout_retention_not_pass')
PY2
    pass
    ;;
  NS-NARRATIVEUX-004-IMPL-v1)
    require_file scripts/tools/combined_corrective_rollout_v1_common.py
    require_file scripts/tools/run_ns_narrativeux_rollout_v1.py
    require_file backend/tests/test_ns_narrativeux_rollout_v1.py
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/qa/corrective_rollout_summary_v1.json
    .venv/bin/python -m py_compile \
      scripts/tools/combined_corrective_rollout_v1_common.py \
      scripts/tools/run_ns_narrativeux_rollout_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_narrativeux_rollout_v1.py >/tmp/ns_narrativeux004_guard.out
    require_file artifacts/qa/narrative_ux_corrective_rollout_v1/ui_human_packet_v5_corrective_rollout_v1.json
    require_file artifacts/qa/narrative_ux_corrective_rollout_v1/ui_human_packet_v5_corrective_rollout_v1.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_narrativeux_rollout_v1.py \
      >/tmp/ns_narrativeux004_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

packet = json.loads(Path('artifacts/qa/narrative_ux_corrective_rollout_v1/ui_human_packet_v5_corrective_rollout_v1.json').read_text())
if packet.get('status') != 'PASS':
    raise SystemExit('rollout_narrativeux_not_pass')
if packet.get('cross_surface_id_status') != 'PASS':
    raise SystemExit('rollout_cross_surface_not_pass')
if packet.get('release_status') != 'HOLD':
    raise SystemExit('rollout_release_status_not_hold')
if packet.get('release_reason_codes') != ['RH-STAB-001']:
    raise SystemExit(f"unexpected_release_reason_codes:{packet.get('release_reason_codes')}")
PY2
    pass
    ;;
  QA-NS-CORRECTIVE-ROLLOUT-001-IMPL-v1)
    require_file scripts/tools/combined_corrective_rollout_v1_common.py
    require_file scripts/tools/run_ns_corrective_rollout_qa_v1.py
    require_file backend/tests/test_ns_corrective_rollout_qa_v1.py
    require_file artifacts/qa/narrative_ux_corrective_rollout_v1/ui_human_packet_v5_corrective_rollout_v1.json
    .venv/bin/python -m py_compile \
      scripts/tools/combined_corrective_rollout_v1_common.py \
      scripts/tools/run_ns_corrective_rollout_qa_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_corrective_rollout_qa_v1.py >/tmp/qa_ns_corrective_rollout001_guard.out
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/qa/corrective_rollout_review_v1.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v1/qa/corrective_rollout_review_v1.md
    require_file /Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_corrective_rollout_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_corrective_rollout_v1.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_corrective_rollout_qa_v1.py \
      >/tmp/qa_ns_corrective_rollout001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

review = json.loads(Path('artifacts/e2e_longform_mission_v5_corrective_rollout_v1/qa/corrective_rollout_review_v1.json').read_text())
board = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_corrective_rollout_v1.json').read_text())
if review.get('status') != 'PASS':
    raise SystemExit('rollout_review_not_pass')
if review.get('rollout_reason_codes') != []:
    raise SystemExit(f"unexpected_rollout_reason_codes:{review.get('rollout_reason_codes')}")
if board.get('rollout_status') != 'PASS':
    raise SystemExit('board_rollout_status_not_pass')
if board.get('cutover_status') != 'HOLD':
    raise SystemExit('board_cutover_status_not_hold')
if board.get('cutover_reason_codes') != ['RH-STAB-001']:
    raise SystemExit(f"unexpected_board_cutover_reason_codes:{board.get('cutover_reason_codes')}")
PY2
    pass
    ;;
  NS-CORRECTIVE-REVIEWPACK-ROLLOUT-001-IMPL-v1)
    require_file scripts/tools/dual_track_followup_v1_common.py
    require_file scripts/tools/build_chatgpt_review_packet_rollout_v1.py
    require_file scripts/tools/validate_chatgpt_review_packet_rollout_v1.py
    require_file scripts/tools/hash_chatgpt_review_packet_rollout_v1.py
    require_file backend/tests/test_ns_reviewpack_rollout_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json
    .venv/bin/python -m py_compile \
      scripts/tools/dual_track_followup_v1_common.py \
      scripts/tools/build_chatgpt_review_packet_rollout_v1.py \
      scripts/tools/validate_chatgpt_review_packet_rollout_v1.py \
      scripts/tools/hash_chatgpt_review_packet_rollout_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/build_chatgpt_review_packet_rollout_v1.py \
      --rollout-root artifacts/e2e_longform_mission_v5_corrective_rollout_v1 \
      --ux-packet artifacts/qa/narrative_ux_corrective_rollout_v1/ui_human_packet_v5_corrective_rollout_v1.json \
      --hold-board /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json \
      --cutover-checkpoint /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json \
      --out-json /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.json \
      --out-md /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.md \
      >/tmp/ns_corrective_reviewpack_rollout001_build.out
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/validate_chatgpt_review_packet_rollout_v1.py \
      --packet-json /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.json \
      --hold-board /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json \
      --cutover-checkpoint /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json \
      --out-json /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_validation.json \
      --out-md /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_validation.md \
      >/tmp/ns_corrective_reviewpack_rollout001_validate.out
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/hash_chatgpt_review_packet_rollout_v1.py \
      --packet-json /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.json \
      --out-json /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_hashes.json \
      --out-md /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_hashes.md \
      >/tmp/ns_corrective_reviewpack_rollout001_hash.out
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.md
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_validation.json
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_validation.md
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_hashes.json
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_hashes.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_reviewpack_rollout_v1.py \
      >/tmp/ns_corrective_reviewpack_rollout001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

packet = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.json').read_text())
validation = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_validation.json').read_text())
hashes = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_hashes.json').read_text())
if packet.get('track_b_verdict') != 'HOLD':
    raise SystemExit('track_b_verdict_not_hold')
if packet.get('governance_completeness', {}).get('status') != 'PASS':
    raise SystemExit('governance_completeness_not_pass')
if packet.get('narrative_completeness', {}).get('status') != 'UNPROVEN':
    raise SystemExit('narrative_completeness_not_unproven')
if validation.get('status') != 'PASS':
    raise SystemExit('reviewpack_validation_not_pass')
if not any(row.get('label') == 'rollout_story_artifact' for row in packet.get('artifact_index', [])):
    raise SystemExit('missing_rollout_story_artifact_index')
if not any(row.get('label') == 'packet_json' for row in hashes.get('hashes', [])):
    raise SystemExit('missing_packet_json_hash')
PY2
    pass
    ;;
  NS-CORRECTIVE-LINEAGE-001-IMPL-v1)
    require_file scripts/tools/dual_track_followup_v1_common.py
    require_file scripts/tools/backfill_dual_track_lineage_v1.py
    require_file scripts/tools/verify_dual_track_lineage_v1.py
    require_file scripts/tools/render_dual_track_lineage_matrix_v1.py
    require_file backend/tests/test_ns_dual_track_lineage_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json
    .venv/bin/python -m py_compile \
      scripts/tools/dual_track_followup_v1_common.py \
      scripts/tools/backfill_dual_track_lineage_v1.py \
      scripts/tools/verify_dual_track_lineage_v1.py \
      scripts/tools/render_dual_track_lineage_matrix_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/backfill_dual_track_lineage_v1.py \
      --base-story-artifact artifacts/e2e_longform_mission_v5/story/mission_story_artifact_v5.json \
      --rollout-story-artifact artifacts/e2e_longform_mission_v5_corrective_rollout_v1/story/mission_story_artifact_v5_corrective_rollout_v1.json \
      --review-packet /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.json \
      --truth-reports artifacts/e2e_longform_mission_v5/review/mission_artifact_truth_report_v2.json,artifacts/e2e_longform_mission_v5_corrective_rollout_v1/review/mission_artifact_truth_report_v3.json \
      --ui-packets artifacts/qa/full_ui_allbuttons_v1/ui_human_packet_v5.json,artifacts/qa/openclaw_lisa_allbuttons_v1/ui_human_packet_v5.json,artifacts/qa/narrative_ux_corrective_rollout_v1/ui_human_packet_v5_corrective_rollout_v1.json \
      --hold-board /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json \
      --cutover-checkpoint /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json \
      --out-root /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_v1 \
      >/tmp/ns_corrective_lineage001_backfill.out
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/verify_dual_track_lineage_v1.py \
      --base-root artifacts/e2e_longform_mission_v5 \
      --rollout-root artifacts/e2e_longform_mission_v5_corrective_rollout_v1 \
      --hold-board /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json \
      --cutover-checkpoint /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json \
      --out-json /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_verification_v1.json \
      --out-md /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_verification_v1.md \
      >/tmp/ns_corrective_lineage001_verify.out
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/render_dual_track_lineage_matrix_v1.py \
      --lineage-root /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_v1 \
      --out-md /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_matrix_v1.md \
      >/tmp/ns_corrective_lineage001_matrix.out
    require_file /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_v1/dual_track_lineage_bindings_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_v1/dual_track_lineage_bindings_v1.md
    require_file /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_v1/dual_track_lineage_consumer_proof_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_v1/dual_track_lineage_consumer_proof_v1.md
    require_file /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_verification_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_verification_v1.md
    require_file /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_matrix_v1.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_dual_track_lineage_v1.py \
      >/tmp/ns_corrective_lineage001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

verification = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_verification_v1.json').read_text())
manifest = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_v1/dual_track_lineage_bindings_v1.json').read_text())
if verification.get('status') != 'PASS':
    raise SystemExit('lineage_verification_not_pass')
families = {row.get('artifact_family_id') for row in manifest.get('bindings', [])}
if 'artifact-family::mission-v5-base' not in families:
    raise SystemExit('missing_track_a_family')
if 'artifact-family::mission-v5-corrective-rollout-v1' not in families:
    raise SystemExit('missing_track_b_family')
PY2
    pass
    ;;
  NS-CORRECTIVE-ROLLOUT-15K-001-IMPL-v1)
    require_file scripts/tools/rollout_truth_hardening_v1_common.py
    require_file scripts/tools/run_ns_corrective_rollout_15k_v1.py
    require_file backend/tests/test_ns_corrective_rollout_15k_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_verification_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json
    .venv/bin/python -m py_compile \
      scripts/tools/rollout_truth_hardening_v1_common.py \
      scripts/tools/run_ns_corrective_rollout_15k_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_corrective_rollout_15k_v1.py \
      >/tmp/ns_corrective_rollout_15k001_guard.out
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v2/story/short_story_output_v5_corrective_rollout_v2.md
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v2/story/mission_story_artifact_v5_corrective_rollout_v2.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v2/review/mission_publishability_review_v5_corrective_rollout_v2.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v2/review/mission_artifact_truth_report_v4_corrective_rollout_v2.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v2/qa/meta_leak_report_rollout_v2.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v2/qa/chapter_repetition_report_rollout_v2.json
    require_file artifacts/e2e_longform_mission_v5_corrective_rollout_v2/retention_receipt_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/rollout_15k_metric_report_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/rollout_15k_metric_report_v1.md
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_corrective_rollout_15k_v1.py \
      >/tmp/ns_corrective_rollout_15k001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

story = json.loads(Path('artifacts/e2e_longform_mission_v5_corrective_rollout_v2/story/mission_story_artifact_v5_corrective_rollout_v2.json').read_text())
metric = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/rollout_15k_metric_report_v1.json').read_text())
packet = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.json').read_text())
retention = json.loads(Path('artifacts/e2e_longform_mission_v5_corrective_rollout_v2/retention_receipt_v1.json').read_text())
if story.get('chapter_count') != 15:
    raise SystemExit('rollout15k_chapter_count_mismatch')
if story.get('word_count', 0) < 15000:
    raise SystemExit('rollout15k_word_count_too_low')
if story.get('word_count_method') != 'cjk_character_count':
    raise SystemExit('rollout15k_word_count_method_mismatch')
if metric.get('status') != 'PASS':
    raise SystemExit('rollout15k_metric_not_pass')
if packet.get('narrative_completeness', {}).get('status') != 'PROVEN':
    raise SystemExit('rollout15k_packet_not_proven')
if packet.get('release_readiness') != 'NO_GO':
    raise SystemExit('rollout15k_release_readiness_mismatch')
if retention.get('durable_output_status') != 'PASS':
    raise SystemExit('rollout15k_retention_not_pass')
if retention.get('rollout_v1_no_overwrite_check', {}).get('passed') is not True:
    raise SystemExit('rollout15k_rollout_v1_overwrite_check_failed')
PY2
    pass
    ;;
  QA-NS-ROLLOUT-15K-001-IMPL-v1)
    require_file scripts/tools/rollout_truth_hardening_v1_common.py
    require_file scripts/tools/run_ns_rollout_15k_qa_v1.py
    require_file backend/tests/test_ns_rollout_15k_qa_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/rollout_15k_metric_report_v1.json
    .venv/bin/python -m py_compile \
      scripts/tools/rollout_truth_hardening_v1_common.py \
      scripts/tools/run_ns_rollout_15k_qa_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_rollout_15k_qa_v1.py \
      >/tmp/qa_ns_rollout_15k001_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/rollout_15k_qa_review_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/rollout_15k_qa_review_v1.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_rollout_15k_qa_v1.py \
      >/tmp/qa_ns_rollout_15k001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

review = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/rollout_15k_qa_review_v1.json').read_text())
if review.get('status') != 'PASS':
    raise SystemExit('rollout15k_qa_not_pass')
if review.get('reason_codes') != []:
    raise SystemExit(f"unexpected_rollout15k_reason_codes:{review.get('reason_codes')}")
if review.get('governance_completeness', {}).get('status') != 'PASS':
    raise SystemExit('rollout15k_governance_not_pass')
if review.get('narrative_completeness', {}).get('status') != 'PASS':
    raise SystemExit('rollout15k_narrative_not_pass')
if review.get('release_status') != 'HOLD':
    raise SystemExit('rollout15k_release_status_not_hold')
if review.get('release_reason_codes') != ['RH-STAB-001']:
    raise SystemExit(f"unexpected_rollout15k_release_reason_codes:{review.get('release_reason_codes')}")
PY2
    pass
    ;;
  NS-REVIEWPACK-ROLLOUT-REFRESH-001-IMPL-v1)
    require_file scripts/tools/rollout_truth_hardening_v1_common.py
    require_file scripts/tools/run_ns_reviewpack_rollout_refresh_v1.py
    require_file scripts/tools/validate_chatgpt_review_packet_rollout_v2.py
    require_file scripts/tools/hash_chatgpt_review_packet_rollout_v2.py
    require_file backend/tests/test_ns_reviewpack_rollout_refresh_v1.py
    require_file backend/tests/test_ns_corrective_rollout_15k_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/rollout_15k_qa_review_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json
    .venv/bin/python -m py_compile \
      scripts/tools/rollout_truth_hardening_v1_common.py \
      scripts/tools/run_ns_reviewpack_rollout_refresh_v1.py \
      scripts/tools/validate_chatgpt_review_packet_rollout_v2.py \
      scripts/tools/hash_chatgpt_review_packet_rollout_v2.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_reviewpack_rollout_refresh_v1.py \
      >/tmp/ns_reviewpack_rollout_refresh001_build.out
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/validate_chatgpt_review_packet_rollout_v2.py \
      --packet-json /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.json \
      --hold-board /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json \
      --cutover-checkpoint /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json \
      --out-json /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2_validation.json \
      --out-md /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2_validation.md \
      >/tmp/ns_reviewpack_rollout_refresh001_validate.out
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/hash_chatgpt_review_packet_rollout_v2.py \
      --packet-json /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.json \
      --out-json /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2_hashes.json \
      --out-md /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2_hashes.md \
      >/tmp/ns_reviewpack_rollout_refresh001_hash.out
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.md
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2_validation.json
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2_validation.md
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2_hashes.json
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2_hashes.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_corrective_rollout_15k_v1.py \
      backend/tests/test_ns_reviewpack_rollout_refresh_v1.py \
      >/tmp/ns_reviewpack_rollout_refresh001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

packet = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.json').read_text())
validation = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2_validation.json').read_text())
hashes = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2_hashes.json').read_text())
if packet.get('governance_completeness', {}).get('status') != 'PASS':
    raise SystemExit('reviewpack_refresh_governance_not_pass')
if packet.get('governance_completeness', {}).get('checks', {}).get('qa_status') is not True:
    raise SystemExit('reviewpack_refresh_qa_status_not_true')
if packet.get('narrative_completeness', {}).get('status') != 'PROVEN':
    raise SystemExit('reviewpack_refresh_narrative_not_proven')
if validation.get('status') != 'PASS':
    raise SystemExit('reviewpack_refresh_validation_not_pass')
if not any(row.get('label') == 'rollout_15k_qa_review_v1' for row in packet.get('artifact_index', [])):
    raise SystemExit('reviewpack_refresh_missing_qa_artifact')
if not any(row.get('label') == 'packet_json' for row in hashes.get('hashes', [])):
    raise SystemExit('reviewpack_refresh_missing_packet_hash')
PY2
    pass
    ;;
  QA-NS-RELEASE-TRUTH-RECERT-001-IMPL-v1)
    require_file scripts/tools/run_ns_release_truth_recert_v1.py
    require_file backend/tests/test_ns_release_truth_recert_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/rollout_15k_qa_review_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json
    .venv/bin/python -m py_compile \
      scripts/tools/rollout_truth_hardening_v1_common.py \
      scripts/tools/run_ns_release_truth_recert_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_release_truth_recert_v1.py \
      >/tmp/qa_ns_release_truth_recert001_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/release_truth_recert_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/release_truth_recert_v1.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_release_truth_recert_v1.py \
      >/tmp/qa_ns_release_truth_recert001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

report = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/release_truth_recert_v1.json').read_text())
if report.get('status') != 'PASS':
    raise SystemExit('release_truth_recert_not_pass')
if report.get('reason_codes') != []:
    raise SystemExit(f"unexpected_release_truth_recert_reason_codes:{report.get('reason_codes')}")
if report.get('release_status') != 'HOLD':
    raise SystemExit('release_truth_recert_release_status_not_hold')
if report.get('release_readiness') != 'NO_GO':
    raise SystemExit('release_truth_recert_release_readiness_not_no_go')
    if report.get('release_reason_codes') != ['RH-STAB-001']:
      raise SystemExit(f"unexpected_release_truth_recert_hold_reasons:{report.get('release_reason_codes')}")
PY2
    pass
    ;;
  NS-RUNJSON-EVIDENCE-HARDENING-001-IMPL-v1)
    require_file scripts/tools/truth_seal_hardening_v1_common.py
    require_file scripts/tools/run_ns_runjson_evidence_hardening_v1.py
    require_file backend/tests/test_ns_runjson_evidence_hardening_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/NS-CORRECTIVE-ROLLOUT-15K-001-IMPL-v1/NS-CORRECTIVE-ROLLOUT-15K-001-IMPL-v1_run.json
    require_file /Users/dylanyeh/plane_import/audit/v3/QA-NS-ROLLOUT-15K-001-IMPL-v1/QA-NS-ROLLOUT-15K-001-IMPL-v1_run.json
    require_file /Users/dylanyeh/plane_import/audit/v3/NS-REVIEWPACK-ROLLOUT-REFRESH-001-IMPL-v1/NS-REVIEWPACK-ROLLOUT-REFRESH-001-IMPL-v1_run.json
    require_file /Users/dylanyeh/plane_import/audit/v3/QA-NS-RELEASE-TRUTH-RECERT-001-IMPL-v1/QA-NS-RELEASE-TRUTH-RECERT-001-IMPL-v1_run.json
    .venv/bin/python -m py_compile \
      scripts/tools/truth_seal_hardening_v1_common.py \
      scripts/tools/run_ns_runjson_evidence_hardening_v1.py
    pass
    ;;
  QA-NS-TRUTH-SEAL-ALIGNMENT-001-IMPL-v1)
    require_file scripts/tools/truth_seal_hardening_v1_common.py
    require_file scripts/tools/run_ns_truth_seal_alignment_v1.py
    require_file backend/tests/test_ns_truth_seal_alignment_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/executable_evidence_capture_report_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_release_hold_board_v2.json
    require_file /Users/dylanyeh/plane_import/audit/v3/novel_system_cutover_checkpoint_v2.json
    .venv/bin/python -m py_compile \
      scripts/tools/truth_seal_hardening_v1_common.py \
      scripts/tools/run_ns_truth_seal_alignment_v1.py
    pass
    ;;
  NS-CORRECTIVE-ROLLOUT-15K-001-RECERT-v1)
    require_file scripts/tools/run_ns_rollout_15k_recert_v1.py
    require_file backend/tests/test_ns_rollout_15k_recert_v1.py
    .venv/bin/python -m py_compile scripts/tools/run_ns_rollout_15k_recert_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_rollout_15k_recert_v1.py >/tmp/ns_rollout_15k_recert_v1_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/rollout_15k_metric_report_v1.json
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_rollout_15k_recert_v1.py \
      >/tmp/ns_rollout_15k_recert_v1_pytest.out
    pass
    ;;
  QA-NS-ROLLOUT-15K-001-RECERT-v1)
    require_file scripts/tools/run_ns_rollout_15k_qa_recert_v1.py
    require_file backend/tests/test_ns_rollout_15k_qa_recert_v1.py
    .venv/bin/python -m py_compile scripts/tools/run_ns_rollout_15k_qa_recert_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_rollout_15k_qa_recert_v1.py >/tmp/qa_ns_rollout_15k_recert_v1_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/rollout_15k_qa_review_v1.json
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_rollout_15k_qa_recert_v1.py \
      >/tmp/qa_ns_rollout_15k_recert_v1_pytest.out
    pass
    ;;
  NS-REVIEWPACK-ROLLOUT-REFRESH-001-RECERT-v1)
    require_file scripts/tools/run_ns_reviewpack_rollout_refresh_recert_v1.py
    require_file backend/tests/test_ns_reviewpack_rollout_refresh_recert_v1.py
    .venv/bin/python -m py_compile scripts/tools/run_ns_reviewpack_rollout_refresh_recert_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_reviewpack_rollout_refresh_recert_v1.py >/tmp/ns_reviewpack_rollout_refresh_recert_v1_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.json
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_reviewpack_rollout_refresh_recert_v1.py \
      >/tmp/ns_reviewpack_rollout_refresh_recert_v1_pytest.out
    pass
    ;;
  QA-NS-RELEASE-TRUTH-RECERT-001-RECERT-v1)
    require_file scripts/tools/run_ns_release_truth_recert_reseal_v1.py
    require_file backend/tests/test_ns_release_truth_recert_reseal_v1.py
    .venv/bin/python -m py_compile scripts/tools/run_ns_release_truth_recert_reseal_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_release_truth_recert_reseal_v1.py >/tmp/qa_ns_release_truth_recert_001_recert_v1_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/release_truth_recert_v1.json
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_release_truth_recert_reseal_v1.py \
      >/tmp/qa_ns_release_truth_recert_001_recert_v1_pytest.out
    pass
    ;;
  NS-RUNJSON-EVIDENCE-HARDENING-001-RECERT-v1)
    require_file scripts/tools/truth_seal_recert_v1_common.py
    require_file scripts/tools/run_ns_runjson_evidence_capture_refresh_v1.py
    require_file backend/tests/test_ns_runjson_evidence_capture_refresh_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/NS-CORRECTIVE-ROLLOUT-15K-001-RECERT-v1/NS-CORRECTIVE-ROLLOUT-15K-001-RECERT-v1_run.json
    require_file /Users/dylanyeh/plane_import/audit/v3/QA-NS-ROLLOUT-15K-001-RECERT-v1/QA-NS-ROLLOUT-15K-001-RECERT-v1_run.json
    require_file /Users/dylanyeh/plane_import/audit/v3/NS-REVIEWPACK-ROLLOUT-REFRESH-001-RECERT-v1/NS-REVIEWPACK-ROLLOUT-REFRESH-001-RECERT-v1_run.json
    require_file /Users/dylanyeh/plane_import/audit/v3/QA-NS-RELEASE-TRUTH-RECERT-001-RECERT-v1/QA-NS-RELEASE-TRUTH-RECERT-001-RECERT-v1_run.json
    .venv/bin/python -m py_compile \
      scripts/tools/truth_seal_recert_v1_common.py \
      scripts/tools/run_ns_runjson_evidence_capture_refresh_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_runjson_evidence_capture_refresh_v1.py >/tmp/ns_runjson_evidence_capture_refresh_v1_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/executable_evidence_capture_report_v1.json
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_runjson_evidence_capture_refresh_v1.py \
      >/tmp/ns_runjson_evidence_capture_refresh_v1_pytest.out
    pass
    ;;
  QA-NS-TRUTH-SEAL-ALIGNMENT-001-RECERT-v1)
    require_file scripts/tools/truth_seal_recert_v1_common.py
    require_file scripts/tools/run_ns_truth_seal_alignment_refresh_v1.py
    require_file backend/tests/test_ns_truth_seal_alignment_refresh_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/executable_evidence_capture_report_v1.json
    .venv/bin/python -m py_compile \
      scripts/tools/truth_seal_recert_v1_common.py \
      scripts/tools/run_ns_truth_seal_alignment_refresh_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_truth_seal_alignment_refresh_v1.py >/tmp/qa_ns_truth_seal_alignment_recert_v1_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/truth_seal_alignment_report_v1.json
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_truth_seal_alignment_refresh_v1.py \
      >/tmp/qa_ns_truth_seal_alignment_recert_v1_pytest.out
    pass
    ;;
  NS-HISTORICAL-EVIDENCE-SUPERSEDE-001-IMPL-v1)
    require_file scripts/tools/run_ns_historical_evidence_supersede_v1.py
    require_file backend/tests/test_ns_historical_evidence_supersede_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/executable_evidence_capture_report_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/truth_seal_alignment_report_v1.json
    .venv/bin/python -m py_compile scripts/tools/run_ns_historical_evidence_supersede_v1.py
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python scripts/tools/run_ns_historical_evidence_supersede_v1.py >/tmp/ns_historical_evidence_supersede_v1_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/historical_evidence_supersede_report_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/historical_evidence_supersede_matrix_v1.md
    PYTHONPATH=$PWD/scripts/tools:$PWD .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_historical_evidence_supersede_v1.py \
      >/tmp/ns_historical_evidence_supersede_v1_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

report = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/historical_evidence_supersede_report_v1.json').read_text())
if report.get('status') != 'PASS':
    raise SystemExit('historical_supersede_not_pass')
if report.get('historical_guard_only_count') != 4:
    raise SystemExit('historical_guard_only_count_mismatch')
if report.get('recert_truth_sealed_count') != 4:
    raise SystemExit('recert_truth_sealed_count_mismatch')
if len(report.get('mappings', [])) != 4:
    raise SystemExit('supersede_mapping_count_mismatch')
for row in report['mappings']:
    if row.get('supersede_status') != 'PASS':
        raise SystemExit(f"supersede_row_not_pass:{row.get('historical_task_id')}")
    if row.get('archival_only') is not True or row.get('release_primary') is not True:
        raise SystemExit(f"supersede_flags_mismatch:{row.get('historical_task_id')}")
PY2
    pass
    ;;
  NS-STABILITY-GAP-DIAG-001-IMPL-v1)
    require_file scripts/tools/run_ns_stability_gap_diag_v1.py
    require_file backend/tests/test_ns_stability_gap_diag_v1.py
    require_file /Users/dylanyeh/plane_import/audit/v3/stability_window_report_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/stability_window_timeline_v1.jsonl
    require_file /Users/dylanyeh/plane_import/audit/v3/entrypoint_heartbeat_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/entrypoint_next_task_gate_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/entrypoint_evidence_gate_v1.json
    .venv/bin/python -m py_compile \
      scripts/tools/run_ns_stability_gap_diag_v1.py \
      backend/tests/test_ns_stability_gap_diag_v1.py
    .venv/bin/python scripts/tools/run_ns_stability_gap_diag_v1.py >/tmp/ns_stability_gap_diag001_guard.out
    require_file /Users/dylanyeh/plane_import/audit/v3/stability_gap_diagnostic_report_v1.json
    require_file /Users/dylanyeh/plane_import/audit/v3/stability_gap_diagnostic_report_v1.md
    require_file /Users/dylanyeh/plane_import/audit/v3/stability_gap_fix_plan_v1.md
    .venv/bin/python -m pytest -q --no-cov -o addopts= \
      backend/tests/test_ns_stability_gap_diag_v1.py \
      >/tmp/ns_stability_gap_diag001_pytest.out
    .venv/bin/python - <<'PY2'
import json
from pathlib import Path

report = json.loads(Path('/Users/dylanyeh/plane_import/audit/v3/stability_gap_diagnostic_report_v1.json').read_text())
if report.get('status') != 'PASS':
    raise SystemExit('stability_gap_diag_not_pass')
if report.get('release_guidance') != 'HOLD':
    raise SystemExit('stability_gap_diag_release_guidance_not_hold')
if report.get('release_or_cutover_override') is not False:
    raise SystemExit('stability_gap_diag_override_not_false')
if report.get('root_cause', {}).get('category') not in {
    'launchd_runtime_gap',
    'heartbeat_append_gap',
    'queue_poll_gap',
    'evidence_poll_gap',
    'unknown_needs_manual_followup',
}:
    raise SystemExit('stability_gap_diag_invalid_root_cause')
if not report.get('active_window_gaps'):
    raise SystemExit('stability_gap_diag_missing_gaps')
largest = max(row['gap_minutes'] for row in report['active_window_gaps'])
if report.get('largest_relevant_gap', {}).get('gap_minutes') != largest:
    raise SystemExit('stability_gap_diag_largest_gap_mismatch')
PY2
    pass
    ;;
  *)
    fail "task_guard_case_not_implemented:${TASK_ID}"
    ;;
esac
