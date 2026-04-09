from __future__ import annotations

import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = REPO_ROOT / "docs/ssot/novel_system_module_registry_v4.json"
CODE_PROMPT_MAP_PATH = REPO_ROOT / "docs/ssot/novel_system_module_code_prompt_map_v1.json"
TASKMAP_JSON_PATH = REPO_ROOT / "docs/taskmaps/novel_system_expanded_taskmap_v1.json"
TASKMAP_MD_PATH = REPO_ROOT / "docs/taskmaps/novel_system_expanded_taskmap_v1.md"
ATLAS_PATH = REPO_ROOT / "docs/arch/novel_system_architecture_atlas_v1.md"
LEGACY_MATRIX_PATH = REPO_ROOT / "docs/arch/novel_system_legacy_deprecation_matrix_v1.md"
DOCKER_TRUTH_PATH = REPO_ROOT / "docs/ssot/novel_system_runtime_docker_truth_v1.json"
COMPOSE_PATH = REPO_ROOT / "deploy/docker-compose.yml"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def test_convergence_artifacts_exist_and_cover_all_surfaced_modules():
    registry = _load_json(REGISTRY_PATH)
    code_prompt_map = _load_json(CODE_PROMPT_MAP_PATH)

    assert ATLAS_PATH.exists()
    assert LEGACY_MATRIX_PATH.exists()
    assert TASKMAP_JSON_PATH.exists()
    assert TASKMAP_MD_PATH.exists()
    assert DOCKER_TRUTH_PATH.exists()

    registry_ids = {module["module_id"] for module in registry["modules"]}
    map_ids = {module["module_id"] for module in code_prompt_map["modules"]}
    assert registry_ids == map_ids
    assert len(map_ids) == 12


def test_truth_001_registry_and_code_prompt_map_are_consistent():
    registry = _load_json(REGISTRY_PATH)
    code_prompt_map = _load_json(CODE_PROMPT_MAP_PATH)
    taskmap = _load_json(TASKMAP_JSON_PATH)
    docker_truth = _load_json(DOCKER_TRUTH_PATH)
    code_prompt_by_id = {module["module_id"]: module for module in code_prompt_map["modules"]}
    registry_by_id = {module["module_id"]: module for module in registry["modules"]}

    for module in registry["modules"]:
        mapped = code_prompt_by_id[module["module_id"]]
        assert module["runtime_tier"] == mapped["runtime_tier"]
        assert module["runtime_truth_status"] == mapped["runtime_truth_status"]
        assert module["docker_runtime_roots"] == mapped["docker_runtime_roots"]
        assert module["known_gaps"] == mapped["known_gaps"]
        for docker_root in module["docker_runtime_roots"]:
            assert docker_root in (
                docker_truth["runtime_prompt_roots"]
                + [docker_truth["hotcore_root_contract"]]
                + docker_truth["reference_only_prompt_roots"]
            )

    for entry in taskmap["entries"]:
        module = registry_by_id.get(entry["module"])
        if module is None:
            continue
        assert entry["runtime_tier"] == module["runtime_tier"]
        assert entry["runtime_truth_status"] == module["runtime_truth_status"]


def test_runtime_spine_and_module_headings_are_exposed_in_atlas():
    atlas = ATLAS_PATH.read_text()

    for heading in [
        "## Runtime Spine",
        "### WritingDesk",
        "### Orchestrator",
        "### PromptEngine",
        "### StoryEngine",
        "### Evaluator",
        "### Revision/feedback",
        "### PromptEngine (`ns.prompt_engine`)",
        "### DBQA (`ns.dbqa`)",
    ]:
        assert heading in atlas


def test_expanded_taskmap_marks_novel_decomp_as_runtime_blocking_gap():
    taskmap = _load_json(TASKMAP_JSON_PATH)
    entries = {entry["task_id"]: entry for entry in taskmap["entries"]}

    decomp_entry = entries["NS-DATA-INGEST-NOVEL-DECOMP-RUNTIME-CHAIN-001"]
    assert decomp_entry["module"] == "ns.data_ingest"
    assert decomp_entry["subdomain"] == "novel_decomp"
    assert decomp_entry["track"] == "runtime_blocking_gaps"
    assert decomp_entry["execute_readiness"] == "runtime_truth_first"


def test_docker_truth_defaults_align_with_compose_contract():
    docker_truth = _load_json(DOCKER_TRUTH_PATH)
    compose = COMPOSE_PATH.read_text()

    assert docker_truth["default_services"] == ["app", "db"]
    assert docker_truth["default_db_provider"] == "mysql"
    assert docker_truth["reference_only_not_loaded"] is True
    assert "../backend/prompts:/app/prompts:ro" in compose
    assert "../knowledge_hot_core:/app/knowledge_hot_core:ro" in compose
    assert "depends_on:" in compose
    assert "condition: service_healthy" in compose
    assert "profiles:" not in compose


def test_taskmap_uses_repo_local_snapshot_sources():
    taskmap = _load_json(TASKMAP_JSON_PATH)

    assert taskmap["source_authority_graph"] == "docs/ssot/source_snapshots/latest_blueprint_family_graph_v13.snapshot.json"
    assert taskmap["source_progress_snapshot"] == "docs/ssot/source_snapshots/latest_blueprint_progress_v12_snapshot_v1.snapshot.json"


def test_legacy_deprecation_matrix_names_replacements():
    legacy_matrix = LEGACY_MATRIX_PATH.read_text()

    assert "docs/module_maps/*" in legacy_matrix
    assert "non-authoritative historical input" in legacy_matrix
    assert "oc_dispatch_codex_job_v4.sh" in legacy_matrix
    assert "plane_import/audit/v3/* as product architecture reading layer" in legacy_matrix
