from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts/tools/ns_module_locator_v1.py"


def _run(*args: str) -> dict:
    completed = subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(completed.stdout)


def test_worldbook_alias_resolution_and_paths():
    payload = _run("--module", "worldbook", "--format", "json")

    assert payload["module_id"] == "ns.worldbook"
    assert payload["bounded_context"] == "data_knowledge"
    assert payload["runtime_tier"] == "runtime_support"
    assert payload["runtime_truth_status"] == "proven"
    assert "backend/app/services/worldbook_service.py" in payload["runtime_paths"]
    assert payload["missing_paths"]["runtime_paths"] == []


def test_prompt_engine_resolves_runtime_prompt_assets():
    payload = _run("--module", "ns.prompt_engine", "--format", "json")

    asset_map = {asset["asset_id"]: asset for asset in payload["resolved_prompt_assets"]}
    assert asset_map["runtime.prompt.writing"]["resolved_source_path"] == "backend/prompts/writing.md"
    assert asset_map["runtime.prompt.writing"]["exists"] is True


def test_story_engine_resolves_internal_prompt_assembly_paths():
    payload = _run("--module", "story_engine", "--format", "json")

    asset_map = {asset["asset_id"]: asset for asset in payload["resolved_prompt_assets"]}
    assert asset_map["internal.story_engine.prompt_assembly"]["resolved_source_paths"] == [
        "backend/app/services/story_engine_service.py",
        "backend/app/services/story_engine/prompt_orchestrator.py",
    ]
    assert asset_map["internal.story_engine.prompt_assembly"]["exists"] is True


def test_orchestrator_process_entrypoint_is_exposed():
    payload = _run("--module", "orchestrator", "--format", "json")

    entrypoints = {entry["flow_id"]: entry for entry in payload["process_entrypoints"]}
    flow = entrypoints["orchestrator.run_chapter"]
    assert "frontend/src/api/orchestrator.ts:OrchestratorAPI.run" in flow["frontend_entrypoints"]
    assert "backend/app/api/routers/orchestrator.py:run_orchestrator" in flow["api_entrypoints"]
    assert "backend/app/services/orchestrator_service.py:OrchestratorService.run_chapter" in flow["service_entrypoints"]


def test_author_experience_process_entrypoints_include_openclaw_panel():
    payload = _run("--module", "author_experience", "--format", "json")

    entrypoints = {entry["flow_id"]: entry for entry in payload["process_entrypoints"]}
    flow = entrypoints["writingdesk.openclaw_assistant_plan"]
    assert "frontend/src/views/WritingDesk.vue" in flow["frontend_entrypoints"]
    assert (
        "frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue:runAssistant"
        in flow["frontend_entrypoints"]
    )
    assert "backend/app/api/routers/openclaw_assistant.py:build_assistant_plan" in flow["api_entrypoints"]


def test_author_experience_snapshot_read_includes_frontend_wrapper():
    payload = _run("--module", "author_experience", "--format", "json")

    entrypoints = {entry["flow_id"]: entry for entry in payload["process_entrypoints"]}
    flow = entrypoints["writingdesk.snapshot_read"]
    assert "frontend/src/api/writingdeskSnapshots.ts:WritingDeskSnapshotsAPI.getIndex" in flow["frontend_entrypoints"]
    assert "backend/app/api/writingdesk_snapshot_api_v1.py:get_snapshot_index" in flow["api_entrypoints"]


def test_path_lookup_resolves_writingdesk_view_to_author_experience():
    payload = _run("--path", "frontend/src/views/WritingDesk.vue", "--format", "json")

    assert payload["module_id"] == "ns.writingdesk"
    assert payload["path_lookup"]["matched_path"] == "frontend/src/views/WritingDesk.vue"
    assert payload["path_lookup"]["matched_field"] == "owner_paths"


def test_path_lookup_prefers_prompt_engine_ownership_over_prompt_consumers():
    payload = _run("--path", "backend/prompts/writing.md", "--format", "json")

    assert payload["module_id"] == "ns.prompt_engine"
    also = {item["module_id"] for item in payload["path_lookup"]["also_matched_modules"]}
    assert "ns.orchestrator" in also


def test_author_experience_alias_resolves_to_writingdesk():
    payload = _run("--module", "author_experience", "--format", "json")

    assert payload["module_id"] == "ns.writingdesk"
    assert payload["runtime_tier"] == "authoring_surface"


def test_path_lookup_resolves_novel_decomp_to_data_ingest():
    payload = _run("--path", "backend/app/services/ingest/novel_decomp_engine.py", "--format", "json")

    assert payload["module_id"] == "ns.data_ingest"
    assert payload["runtime_truth_status"] == "partial"
    assert "backend/app/services/ingest/novel_decomp_engine.py" in payload["runtime_paths"]


def test_prompt_engine_exposes_docker_runtime_roots():
    payload = _run("--module", "ns.prompt_engine", "--format", "json")

    assert "/app/prompts" in payload["docker_runtime_roots"]
    assert "/app/knowledge_hot_core" in payload["docker_runtime_roots"]
