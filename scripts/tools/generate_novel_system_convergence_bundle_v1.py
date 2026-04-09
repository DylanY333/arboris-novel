from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]
PLANE_AUDIT_ROOT = Path("/Users/dylanyeh/plane_import/audit/v3")
SNAPSHOT_ROOT = REPO_ROOT / "docs/ssot/source_snapshots"

REGISTRY_PATH = REPO_ROOT / "docs/ssot/novel_system_module_registry_v4.json"
ACTIVE_POINTER_PATH = REPO_ROOT / "docs/ssot/novel_system_module_registry_active_v1.json"
PROMPT_LOCATOR_PATH = REPO_ROOT / "docs/ssot/novel_system_runtime_prompt_locator_v1.json"
PROMPT_CLASSIFICATION_PATH = REPO_ROOT / "docs/ssot/prompt_asset_classification_v1.md"

FAMILY_GRAPH_SNAPSHOT_PATH = SNAPSHOT_ROOT / "latest_blueprint_family_graph_v13.snapshot.json"
PROGRESS_SNAPSHOT_PATH = SNAPSHOT_ROOT / "latest_blueprint_progress_v12_snapshot_v1.snapshot.json"
REGISTRY_AUTHORITATIVE_SNAPSHOT_PATH = SNAPSHOT_ROOT / "novel_system_module_registry_authoritative_v4.snapshot.json"
REGISTRY_CANDIDATE_SNAPSHOT_PATH = SNAPSHOT_ROOT / "novel_system_module_registry_candidate_v2.snapshot.json"
WORLDBOOK_QA_SNAPSHOT_PATH = SNAPSHOT_ROOT / "worldbook_surfacing_unblocker_qa_report_v1.snapshot.json"
CHARACTER_QA_SNAPSHOT_PATH = SNAPSHOT_ROOT / "character_surfacing_unblocker_qa_report_v1.snapshot.json"

CODE_PROMPT_MAP_PATH = REPO_ROOT / "docs/ssot/novel_system_module_code_prompt_map_v1.json"
ATLAS_PATH = REPO_ROOT / "docs/arch/novel_system_architecture_atlas_v1.md"
LEGACY_MATRIX_PATH = REPO_ROOT / "docs/arch/novel_system_legacy_deprecation_matrix_v1.md"
DOCKER_TRUTH_JSON_PATH = REPO_ROOT / "docs/ssot/novel_system_runtime_docker_truth_v1.json"
DOCKER_TRUTH_MD_PATH = REPO_ROOT / "docs/arch/novel_system_runtime_docker_truth_v1.md"
TASKMAP_JSON_PATH = REPO_ROOT / "docs/taskmaps/novel_system_expanded_taskmap_v1.json"
TASKMAP_MD_PATH = REPO_ROOT / "docs/taskmaps/novel_system_expanded_taskmap_v1.md"


def _utcnow() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _module_summary(module: dict[str, Any]) -> str:
    purpose = module.get("purpose")
    if purpose:
        return purpose
    return f"{module['module_name']} runtime surface."


def _asset_paths(ownership: dict[str, Any]) -> list[str]:
    assets = []
    for item in ownership.get("assets", []):
        for field in ("source_path", "source_root", "runtime_root", "source_index"):
            value = item.get(field)
            if isinstance(value, str):
                assets.append(value)
    return sorted(dict.fromkeys(assets))


def _runtime_prompt_assets(module: dict[str, Any]) -> list[str]:
    assets: list[str] = []
    for item in module.get("prompt_assets", []):
        for field in ("source_path", "runtime_root", "source_root", "source_index"):
            value = item.get(field)
            if isinstance(value, str):
                assets.append(value)
        for path in item.get("source_paths", []):
            if isinstance(path, str):
                assets.append(path)
    assets.extend(_asset_paths(module.get("prompt_ownership", {})))
    return sorted(dict.fromkeys(assets))


def _existing_paths(paths: list[str]) -> list[str]:
    return [path for path in paths if (REPO_ROOT / path).exists()]


MODULE_ENRICHMENTS: dict[str, dict[str, Any]] = {
    "ns.data_ingest": {
        "display_name": "Data Ingest",
        "runtime_tier": "runtime_support",
        "runtime_truth_status": "partial",
        "purpose": "Own novel decomposition, decomp-to-rag conversion, chapter ingestion, and author-facing ingest entrypoints.",
        "owner_paths_add": [
            "backend/app/services/ingest/novel_decomp_engine.py",
            "backend/app/services/ingest/decomp_to_rag_adapter.py",
            "backend/app/services/ingest_pipeline.py",
            "backend/app/services/chapter_ingest_service.py",
            "backend/app/api/routers/import_and_extraction.py",
        ],
        "runtime_paths_add": [
            "backend/app/services/ingest/novel_decomp_engine.py",
            "backend/app/services/ingest/decomp_to_rag_adapter.py",
            "backend/app/services/ingest_pipeline.py",
            "backend/app/services/chapter_ingest_service.py",
            "backend/app/api/routers/import_and_extraction.py",
            "frontend/src/views/NovelImport.vue",
            "frontend/src/views/RAGIngestionView.vue",
            "frontend/src/views/KnowledgeInboxView.vue",
        ],
        "public_contract_refs_add": [
            "openspec/specs/system/novel_decomposition_pipeline_spec.md",
            "openspec/specs/ingest/ingest_engine_pattern_contract_spec.md",
        ],
        "ui_surfaces_add": [
            "frontend/src/views/NovelImport.vue",
            "frontend/src/views/RAGIngestionView.vue",
            "frontend/src/views/KnowledgeInboxView.vue",
        ],
        "api_surfaces_add": [
            "backend/app/api/routers/import_and_extraction.py",
            "backend/app/api/routers/rag_engine.py",
            "backend/app/api/routers/writer.py",
        ],
        "test_refs_add": [
            "backend/tests/test_novel_decomp_engine.py",
            "backend/tests/services/ingest/test_decomp_to_rag_adapter.py",
            "backend/tests/test_ingest_scripts.py",
        ],
        "process_entrypoints": [
            {
                "flow_id": "data_ingest.novel_decomp",
                "frontend_entrypoints": [
                    "frontend/src/views/NovelImport.vue",
                    "frontend/src/views/RAGIngestionView.vue",
                    "frontend/src/views/KnowledgeInboxView.vue",
                ],
                "api_entrypoints": [
                    "backend/app/api/routers/import_and_extraction.py",
                    "backend/app/api/routers/rag_engine.py:ingest_rag",
                    "backend/app/api/routers/writer.py:ingest_chapter",
                ],
                "service_entrypoints": [
                    "backend/app/services/ingest/novel_decomp_engine.py:decompose_novel",
                    "backend/app/services/ingest/decomp_to_rag_adapter.py",
                    "backend/app/services/ingest_pipeline.py:IngestPipeline",
                    "backend/app/services/chapter_ingest_service.py:ChapterIngestionService",
                ],
                "prompt_entrypoints": [
                    "backend/prompts/extraction.md",
                    "backend/prompts/character_extraction.md",
                ],
            }
        ],
        "prompt_ownership": {
            "kind": "explicit_assets",
            "assets": [
                {
                    "asset_id": "runtime.prompt.extraction",
                    "source_path": "backend/prompts/extraction.md",
                },
                {
                    "asset_id": "runtime.prompt.character_extraction",
                    "source_path": "backend/prompts/character_extraction.md",
                },
            ],
        },
        "known_gaps": [
            "Novel Decomp is now navigable inside the main repo, but import/API chain proof remains incomplete and stays a runtime blocking gap until end-to-end ingest evidence exists."
        ],
        "docker_runtime_roots": ["/app/prompts"],
    },
    "ns.template": {
        "display_name": "Template",
        "runtime_tier": "runtime_support",
        "runtime_truth_status": "partial",
        "purpose": "Own template library build, lifecycle, ranking, and reuse logic for orchestrated story generation.",
        "docker_runtime_roots": [],
    },
    "ns.orchestrator": {
        "display_name": "Orchestrator",
        "runtime_tier": "runtime_core",
        "runtime_truth_status": "proven",
        "purpose": "Own top-level chapter execution orchestration across plan assembly, prompt routing, and downstream story/evaluator coordination.",
        "docker_runtime_roots": ["/app/prompts"],
    },
    "ns.story_engine": {
        "display_name": "StoryEngine",
        "runtime_tier": "runtime_core",
        "runtime_truth_status": "proven",
        "purpose": "Own story payload assembly, merged context hydration, prompt assembly handoff, and story execution glue.",
        "docker_runtime_roots": ["/app/prompts"],
    },
    "ns.evaluator": {
        "display_name": "Evaluator",
        "runtime_tier": "runtime_support",
        "runtime_truth_status": "partial",
        "purpose": "Own evaluator signals, scene scoring, rag-setting evaluation, and revision guidance surfaces.",
        "docker_runtime_roots": ["/app/prompts"],
    },
    "ns.prompt_engine": {
        "display_name": "PromptEngine",
        "runtime_tier": "runtime_core",
        "runtime_truth_status": "proven",
        "purpose": "Own canonical runtime prompt registry, prompt blueprint indexing, and hotcore block orchestration.",
        "docker_runtime_roots": ["/app/prompts", "/app/knowledge_hot_core"],
    },
    "ns.character": {
        "display_name": "Character",
        "runtime_tier": "runtime_support",
        "runtime_truth_status": "proven",
        "purpose": "Own character profiles, CITAF analysis, and character context surfaces.",
        "docker_runtime_roots": ["/app/prompts"],
    },
    "ns.worldbook": {
        "display_name": "Worldbook",
        "runtime_tier": "runtime_support",
        "runtime_truth_status": "proven",
        "purpose": "Own world entities, worldbook APIs, and world context payloads consumed by generation flows.",
        "docker_runtime_roots": [],
    },
    "ns.debug_observability": {
        "display_name": "Debug & Observability",
        "runtime_tier": "debug_surface",
        "runtime_truth_status": "proven",
        "purpose": "Own story/rag debug views, trace explain surfaces, and runtime observability entrypoints.",
        "docker_runtime_roots": [],
    },
    "ns.dbqa": {
        "display_name": "DBQA",
        "runtime_tier": "runtime_support",
        "runtime_truth_status": "proven",
        "purpose": "Own runtime database QA, provider health diagnostics, drift visibility, and read-only DBQA APIs.",
        "docker_runtime_roots": [],
    },
    "ns.governance_multichat": {
        "display_name": "Governance & Multi-Chat",
        "runtime_tier": "runtime_support",
        "runtime_truth_status": "partial",
        "purpose": "Own governance registries and multi-chat coordination artifacts, while remaining registry-centric rather than a first-class runtime entrypoint.",
        "docker_runtime_roots": [],
    },
    "ns.writingdesk": {
        "display_name": "WritingDesk",
        "runtime_tier": "authoring_surface",
        "runtime_truth_status": "proven",
        "purpose": "Own author-facing WritingDesk, snapshot read surfaces, and OpenClaw assistant entrypoints.",
        "process_entrypoints": [
            {
                "flow_id": "writingdesk.snapshot_read",
                "frontend_entrypoints": [
                    "frontend/src/views/WritingDesk.vue",
                    "frontend/src/api/writingdeskSnapshots.ts:WritingDeskSnapshotsAPI.getIndex",
                ],
                "api_entrypoints": [
                    "backend/app/api/writingdesk_snapshot_api_v1.py:get_snapshot_index",
                ],
                "service_entrypoints": [
                    "backend/app/services/writingdesk/consume_snapshot_api_v1.py:get_consumed_snapshot",
                ],
                "prompt_entrypoints": [],
            },
            {
                "flow_id": "writingdesk.openclaw_assistant_plan",
                "frontend_entrypoints": [
                    "frontend/src/views/WritingDesk.vue",
                    "frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue:runAssistant",
                    "frontend/src/api/openclawAssistant.ts:buildOpenClawAssistantPlan",
                ],
                "api_entrypoints": [
                    "backend/app/api/routers/openclaw_assistant.py:build_assistant_plan",
                ],
                "service_entrypoints": [
                    "backend/app/services/openclaw_assistant_service.py:OpenClawAssistantService.build_response",
                ],
                "prompt_entrypoints": [
                    "knowledge_hot_core/knowledge_index.json",
                ],
            },
        ],
        "docker_runtime_roots": ["/app/prompts", "/app/knowledge_hot_core"],
    },
}


RUNTIME_SPINE = [
    {
        "stage_name": "WritingDesk",
        "owner_module": "ns.writingdesk",
        "entrypoint_files": [
            "frontend/src/views/WritingDesk.vue",
            "backend/app/api/writingdesk_snapshot_api_v1.py",
            "backend/app/api/routers/openclaw_assistant.py",
        ],
        "input_artifacts": ["Author scene intent", "Snapshot index request", "OpenClaw assistant request"],
        "output_artifacts": ["AuthorSceneRequest", "WritingDesk snapshot payload", "Assistant plan request"],
        "downstream_stage": "Orchestrator",
        "known_gaps": [],
    },
    {
        "stage_name": "Orchestrator",
        "owner_module": "ns.orchestrator",
        "entrypoint_files": [
            "frontend/src/api/orchestrator.ts",
            "backend/app/api/routers/orchestrator.py",
            "backend/app/services/orchestrator_service.py",
        ],
        "input_artifacts": ["AuthorSceneRequest", "Prompt blueprint refs", "RAG context"],
        "output_artifacts": ["Orchestrator run plan", "Prompt selection context", "StoryEngine payload request"],
        "downstream_stage": "PromptEngine",
        "known_gaps": [],
    },
    {
        "stage_name": "PromptEngine",
        "owner_module": "ns.prompt_engine",
        "entrypoint_files": [
            "backend/app/data/prompt_blueprints.py",
            "backend/app/services/prompt_service.py",
            "backend/app/services/prompt_engine/prompt_orchestrator_hotcore_v1.py",
        ],
        "input_artifacts": ["Prompt blueprint ids", "Hotcore block refs", "Prompt ownership metadata"],
        "output_artifacts": ["Resolved runtime prompt set", "Rendered prompt blocks"],
        "downstream_stage": "StoryEngine",
        "known_gaps": [],
    },
    {
        "stage_name": "StoryEngine",
        "owner_module": "ns.story_engine",
        "entrypoint_files": [
            "backend/app/api/routers/story_engine.py",
            "backend/app/services/story_engine_service.py",
            "backend/app/services/story_engine/prompt_orchestrator.py",
        ],
        "input_artifacts": ["StoryEngine payload request", "Resolved prompt set", "Worldbook / character context"],
        "output_artifacts": ["Scene/chapter draft", "Story debug context", "Evaluator input payload"],
        "downstream_stage": "Evaluator",
        "known_gaps": [],
    },
    {
        "stage_name": "Evaluator",
        "owner_module": "ns.evaluator",
        "entrypoint_files": [
            "backend/app/services/evaluation_service.py",
            "backend/app/services/evaluator/scene_evaluator_v1.py",
            "backend/app/services/evaluator/scene_quality_predictor_v1.py",
        ],
        "input_artifacts": ["Scene/chapter draft", "Evaluation prompt", "Context signals"],
        "output_artifacts": ["Evaluator score bundle", "Revision hints", "Preview diagnostics"],
        "downstream_stage": "Revision/feedback",
        "known_gaps": ["Pattern Fit scorer and Revision Advisor remain only partially surfaced."],
    },
    {
        "stage_name": "Revision/feedback",
        "owner_module": "ns.writingdesk",
        "entrypoint_files": [
            "frontend/src/views/WritingDesk.vue",
            "backend/app/api/routers/openclaw_assistant.py",
            "backend/app/services/openclaw_assistant_service.py",
        ],
        "input_artifacts": ["Evaluator score bundle", "Revision hints", "OpenClaw assistant plan"],
        "output_artifacts": ["Next author action", "Prompt block inspection", "Follow-up write request"],
        "downstream_stage": "WritingDesk",
        "known_gaps": [],
    },
]


LEGACY_ITEMS = [
    {
        "legacy_item": "docs/taskmaps/taskmap_openclaw_novel_system_v2.md",
        "disposition": "legacy input",
        "replacement_source": "docs/taskmaps/novel_system_expanded_taskmap_v1.md",
        "removal_condition": "All readers and task routing references migrate to the expanded taskmap and no workflow links point to the v2 taskmap.",
    },
    {
        "legacy_item": "docs/taskmaps/taskmap_openclaw_novel_system_v2.json",
        "disposition": "legacy input",
        "replacement_source": "docs/taskmaps/novel_system_expanded_taskmap_v1.json",
        "removal_condition": "All programmatic task navigation consumes the expanded taskmap instead of the v2 JSON payload.",
    },
    {
        "legacy_item": "/Users/dylanyeh/bin/oc_dispatch_codex_job_v4.sh",
        "disposition": "retained for compatibility",
        "replacement_source": "/Users/dylanyeh/mswea_runner_surface/plane_tools/auto_exec_entrypoint_v1.sh",
        "removal_condition": "No governed Novel System flow invokes the old dual-mac dispatch path.",
    },
    {
        "legacy_item": "docs/module_maps/*",
        "disposition": "non-authoritative historical input",
        "replacement_source": "docs/arch/novel_system_architecture_atlas_v1.md + docs/ssot/novel_system_module_code_prompt_map_v1.json",
        "removal_condition": "All locator, registry, and guard consumers stop requiring module_maps as canonical dependencies.",
    },
    {
        "legacy_item": "scripts/release/append_module*_snapshot.sh",
        "disposition": "archive candidate",
        "replacement_source": "docs/arch/novel_system_legacy_deprecation_matrix_v1.md and direct registry/atlas references",
        "removal_condition": "No release or audit workflow needs snapshot appends into docs/module_maps.",
    },
    {
        "legacy_item": "scripts/guards/* using docs/module_maps/* as hard deps",
        "disposition": "retained for compatibility",
        "replacement_source": "docs/ssot/novel_system_module_registry_v4.json + scripts/tools/ns_module_locator_v1.py",
        "removal_condition": "Guard scripts are rewired to registry/locator or retired entirely.",
    },
    {
        "legacy_item": "backend/prompts/220个/*",
        "disposition": "reference only",
        "replacement_source": "docs/ssot/novel_system_runtime_prompt_locator_v1.json",
        "removal_condition": "A future promotion explicitly lifts individual assets into runtime canonical prompt ownership.",
    },
    {
        "legacy_item": "plane_import/audit/v3/* as product architecture reading layer",
        "disposition": "evidence only",
        "replacement_source": "docs/arch/novel_system_architecture_atlas_v1.md + docs/taskmaps/novel_system_expanded_taskmap_v1.md",
        "removal_condition": "Main repo docs answer module/code/prompt/task navigation without evidence browsing.",
    },
]


def _seal_exists(task_id: str) -> bool:
    seal_path = PLANE_AUDIT_ROOT / task_id / f"{task_id}_seal_result.json"
    return seal_path.exists()


def _entry_status_from_family(row: dict[str, Any]) -> str:
    task_ids = row.get("task_ids", {})
    spec_done = _seal_exists(task_ids.get("spec", ""))
    impl_done = _seal_exists(task_ids.get("impl", ""))
    qa_done = _seal_exists(task_ids.get("qa", ""))
    if qa_done and (impl_done or row.get("auto_promote_impl", False)):
        return "complete"
    if impl_done:
        return "impl_complete"
    if spec_done:
        return "spec_complete"
    return "planned"


def _subdomain_from_family(row: dict[str, Any]) -> str:
    family_id = row["family_id"].lower()
    if "dbqa" in family_id and "product-iteration-002" in family_id:
        return "runtime_diagnostics"
    if "dbqa" in family_id:
        return "runtime_service"
    if "data" in family_id or "ingest" in family_id:
        return "novel_decomp"
    if "template" in family_id:
        return "template_runtime"
    if "evaluator" in family_id:
        return "evaluation_surface"
    if "worldbook" in family_id:
        return "world_context"
    if "character" in family_id:
        return "character_context"
    if "writingdesk" in family_id or "wd-" in family_id or "hook" in family_id:
        return "author_workspace"
    if "prompt" in family_id:
        return "runtime_prompts"
    if "multichat" in family_id:
        return "registry_coordination"
    if "registry" in family_id:
        return "registry_alignment"
    if "docker" in family_id:
        return "runtime_container"
    return "governance"


def _track_from_family(row: dict[str, Any]) -> str:
    family_id = row["family_id"]
    if family_id.startswith("NS-DBQA-RUNTIME-SERVICE-PRODUCT"):
        return "manual_product_iteration"
    if family_id.startswith("NS-AUTHORITY-CONVERGENCE") or family_id.startswith("NS-BACKBONE-REGISTRY-CONSUMER"):
        return "legacy_superseded_governance"
    if family_id.startswith("NS-DBQA-RUNTIME-SERVICE-MANUAL-HANDOFF") or family_id.startswith("NS-DBQA-RUNTIME-SERVICE-AUTHORING"):
        return "manual_product_iteration"
    if row.get("auto_promote_impl"):
        return "auto_frontier_complete"
    if row.get("primary_module_id") == "ns.data_ingest":
        return "runtime_blocking_gaps"
    return "manual_policy_held_residue"


def _execute_readiness(row: dict[str, Any], track: str) -> str:
    module_id = row.get("primary_module_id")
    family_id = row["family_id"]
    if track == "auto_frontier_complete":
        return "ready_now"
    if module_id == "ns.data_ingest":
        return "runtime_truth_first"
    if "docker" in family_id.lower():
        return "blocked_by_docker_truth"
    if track == "legacy_superseded_governance":
        return "blocked_by_legacy_cutover"
    return "spec_first"


def _synthesized_entries() -> list[dict[str, Any]]:
    return [
        {
            "task_id": "NS-RUNTIME-DOCKER-TRUTH-001",
            "module": "ns.prompt_engine",
            "subdomain": "container_runtime",
            "track": "runtime_blocking_gaps",
            "status": "in_progress",
            "blocking_for": ["ns.prompt_engine", "ns.story_engine", "ns.writingdesk"],
            "supersedes": [],
            "evidence_status": "repo_truth_only",
            "runtime_tier": "runtime_core",
            "runtime_truth_status": "proven",
            "execute_readiness": "blocked_by_docker_truth",
        },
        {
            "task_id": "NS-DATA-INGEST-NOVEL-DECOMP-RUNTIME-CHAIN-001",
            "module": "ns.data_ingest",
            "subdomain": "novel_decomp",
            "track": "runtime_blocking_gaps",
            "status": "needs_runtime_chain_proof",
            "blocking_for": ["frontend import flow", "API-backed ingest chain"],
            "supersedes": [],
            "evidence_status": "code_present_but_chain_unproven",
            "runtime_tier": "runtime_support",
            "runtime_truth_status": "partial",
            "execute_readiness": "runtime_truth_first",
        },
        {
            "task_id": "NS-LEGACY-MODULE-MAPS-REWIRE-001",
            "module": "ns.governance_multichat",
            "subdomain": "legacy_replacement",
            "track": "manual_policy_held_residue",
            "status": "planned",
            "blocking_for": ["module_maps deprecation", "guard cleanup"],
            "supersedes": ["docs/module_maps/*"],
            "evidence_status": "historical_input_still_live",
            "runtime_tier": "runtime_support",
            "runtime_truth_status": "partial",
            "execute_readiness": "spec_first",
        },
        {
            "task_id": "NS-DBQA-RUNTIME-SERVICE-PRODUCT-TRACK-001",
            "module": "ns.dbqa",
            "subdomain": "runtime_service",
            "track": "manual_product_iteration",
            "status": "complete",
            "blocking_for": ["NS-DBQA-RUNTIME-SERVICE-REGISTRY-REASSESSMENT-001"],
            "supersedes": ["NS-DBQA-RUNTIME-SERVICE-MANUAL-HANDOFF-001"],
            "evidence_status": "sealed",
            "runtime_tier": "runtime_support",
            "runtime_truth_status": "proven",
            "execute_readiness": "ready_now",
        },
        {
            "task_id": "NS-DBQA-RUNTIME-SERVICE-REGISTRY-REASSESSMENT-001",
            "module": "ns.dbqa",
            "subdomain": "registry_alignment",
            "track": "manual_product_iteration",
            "status": "complete",
            "blocking_for": ["NS-DBQA-RUNTIME-SERVICE-PRODUCT-ITERATION-002"],
            "supersedes": ["NS-DBQA-RUNTIME-SERVICE-PRODUCT-TRACK-001"],
            "evidence_status": "sealed",
            "runtime_tier": "runtime_support",
            "runtime_truth_status": "proven",
            "execute_readiness": "ready_now",
        },
        {
            "task_id": "NS-DBQA-RUNTIME-SERVICE-PRODUCT-ITERATION-002",
            "module": "ns.dbqa",
            "subdomain": "runtime_diagnostics",
            "track": "manual_product_iteration",
            "status": "complete",
            "blocking_for": ["NS-DBQA-RUNTIME-SERVICE-PRODUCT-ITERATION-003"],
            "supersedes": ["NS-DBQA-RUNTIME-SERVICE-REGISTRY-REASSESSMENT-001"],
            "evidence_status": "sealed",
            "runtime_tier": "runtime_support",
            "runtime_truth_status": "proven",
            "execute_readiness": "ready_now",
        },
        {
            "task_id": "NS-DBQA-RUNTIME-SERVICE-PRODUCT-ITERATION-003",
            "module": "ns.dbqa",
            "subdomain": "runtime_diagnostics",
            "track": "manual_product_iteration",
            "status": "planned",
            "blocking_for": [],
            "supersedes": ["NS-DBQA-RUNTIME-SERVICE-PRODUCT-ITERATION-002"],
            "evidence_status": "next_action_from_qa",
            "runtime_tier": "runtime_support",
            "runtime_truth_status": "proven",
            "execute_readiness": "spec_first",
        },
    ]


def _build_taskmap(rows: list[dict[str, Any]], module_map: dict[str, dict[str, Any]]) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    for row in rows:
        module_id = row.get("primary_module_id") or "ns.unknown"
        if module_id not in module_map:
            if "BACKBONE" in row["family_id"] or "AUTHORITY" in row["family_id"]:
                module_id = "ns.governance_multichat"
        module = module_map.get(module_id, {})
        track = _track_from_family(row)
        entry = {
            "task_id": row["family_id"],
            "module": module_id,
            "subdomain": _subdomain_from_family(row),
            "track": track,
            "status": _entry_status_from_family(row),
            "blocking_for": row.get("successor_families", []),
            "supersedes": row.get("historical_aliases", []),
            "evidence_status": "sealed" if _entry_status_from_family(row) == "complete" else "partial_or_policy_held",
            "runtime_tier": module.get("runtime_tier"),
            "runtime_truth_status": module.get("runtime_truth_status"),
            "execute_readiness": _execute_readiness(row, track),
        }
        entries.append(entry)
    entries.extend(_synthesized_entries())
    entries.sort(key=lambda item: (item["track"], item["module"], item["task_id"]))
    bucket_counts: dict[str, int] = {}
    for entry in entries:
        bucket_counts[entry["track"]] = bucket_counts.get(entry["track"], 0) + 1
    return {
        "schema": "novel_system_expanded_taskmap_v1",
        "generated_at_utc": _utcnow(),
        "source_authority_graph": str(FAMILY_GRAPH_SNAPSHOT_PATH.relative_to(REPO_ROOT)),
        "source_progress_snapshot": str(PROGRESS_SNAPSHOT_PATH.relative_to(REPO_ROOT)),
        "task_count": len(entries),
        "bucket_counts": bucket_counts,
        "entries": entries,
    }


def _taskmap_markdown(taskmap: dict[str, Any]) -> str:
    lines = [
        "# Novel System Expanded TaskMap v1",
        "",
        "This taskmap is the main-repo reading layer. It is not a Plane evidence bundle and it does not supersede runtime truth.",
        "",
        "## Bucket Counts",
    ]
    for bucket, count in taskmap["bucket_counts"].items():
        lines.append(f"- `{bucket}`: {count}")
    lines.append("")
    for bucket in [
        "runtime_blocking_gaps",
        "auto_frontier_complete",
        "manual_product_iteration",
        "manual_policy_held_residue",
        "legacy_superseded_governance",
    ]:
        lines.append(f"## {bucket}")
        bucket_entries = [entry for entry in taskmap["entries"] if entry["track"] == bucket]
        if not bucket_entries:
            lines.append("- none")
            lines.append("")
            continue
        for entry in bucket_entries:
            lines.append(
                f"- `{entry['task_id']}` | `{entry['module']}`:{entry['subdomain']} | "
                f"status=`{entry['status']}` | readiness=`{entry['execute_readiness']}`"
            )
            if entry["blocking_for"]:
                lines.append(f"  - blocking_for: {', '.join(entry['blocking_for'])}")
            if entry["supersedes"]:
                lines.append(f"  - supersedes: {', '.join(entry['supersedes'][:6])}")
        lines.append("")
    return "\n".join(lines) + "\n"


def _compose_truth() -> dict[str, Any]:
    return {
        "schema": "novel_system_runtime_docker_truth_v1",
        "generated_at_utc": _utcnow(),
        "default_services": ["app", "db"],
        "profile_services": [],
        "default_db_provider": "mysql",
        "runtime_prompt_roots": ["/app/prompts"],
        "reference_only_prompt_roots": ["/app/prompts/220个"],
        "mounted_repo_paths": [
            "../backend/app:/app/app",
            "../backend/prompts:/app/prompts:ro",
            "../knowledge_hot_core:/app/knowledge_hot_core:ro",
            "../frontend/dist:/usr/share/nginx/html",
            "/Users/dylanyeh/models:/models:ro",
        ],
        "repo_external_dependencies": ["mysql:8.0", "OpenAI-compatible model provider", "/Users/dylanyeh/models"],
        "db_provider_contract": {
            "provider": "mysql",
            "host": "db",
            "port": 3306,
            "database": "arboris",
        },
        "prompt_root_contract": "/app/prompts",
        "hotcore_root_contract": "/app/knowledge_hot_core",
        "reference_only_not_loaded": True,
        "image_prompt_inventory_status": "requires_runtime_parity_check",
    }


def _docker_truth_markdown(payload: dict[str, Any]) -> str:
    return "\n".join(
        [
            "# Novel System Runtime Docker Truth v1",
            "",
            "## Defaults",
            f"- default services: `{', '.join(payload['default_services'])}`",
            f"- default db provider: `{payload['default_db_provider']}`",
            f"- prompt root contract: `{payload['prompt_root_contract']}`",
            f"- hotcore root contract: `{payload['hotcore_root_contract']}`",
            f"- reference-only prompt roots: `{', '.join(payload['reference_only_prompt_roots'])}`",
            f"- reference_only_not_loaded: `{payload['reference_only_not_loaded']}`",
            f"- image prompt inventory status: `{payload['image_prompt_inventory_status']}`",
            "",
            "## Why This Exists",
            "- Docker truth is runtime truth, not deployment garnish.",
            "- The app image and compose defaults must agree on DB provider, prompt roots, and hotcore availability.",
            "",
            "## Mounted Repo Paths",
            *[f"- `{path}`" for path in payload["mounted_repo_paths"]],
            "",
            "## External Dependencies",
            *[f"- `{dep}`" for dep in payload["repo_external_dependencies"]],
            "",
        ]
    ) + "\n"


def _legacy_matrix_markdown() -> str:
    lines = [
        "# Novel System Legacy Deprecation Matrix v1",
        "",
        "| legacy_item | disposition | replacement_source | removal_condition |",
        "| --- | --- | --- | --- |",
    ]
    for item in LEGACY_ITEMS:
        lines.append(
            f"| `{item['legacy_item']}` | {item['disposition']} | `{item['replacement_source']}` | {item['removal_condition']} |"
        )
    return "\n".join(lines) + "\n"


def _atlas_markdown(modules: list[dict[str, Any]], code_prompt_map: dict[str, Any]) -> str:
    module_entries = {entry["module_id"]: entry for entry in code_prompt_map["modules"]}
    lines = [
        "# Novel System Architecture Atlas v1",
        "",
        "Current Gate: `PASS_WITH_HOLD`",
        "",
        "This atlas is the main-repo navigation layer. It replaces evidence-first reading and points readers to code, prompts, UI/API surfaces, tests, and known gaps.",
        "",
        "## Runtime Spine",
    ]
    for stage in RUNTIME_SPINE:
        lines.extend(
            [
                f"### {stage['stage_name']}",
                f"- owner_module: `{stage['owner_module']}`",
                f"- entrypoint_files: {', '.join(f'`{path}`' for path in stage['entrypoint_files'])}",
                f"- input_artifacts: {', '.join(stage['input_artifacts'])}",
                f"- output_artifacts: {', '.join(stage['output_artifacts'])}",
                f"- downstream_stage: `{stage['downstream_stage']}`",
                f"- known_gaps: {', '.join(stage['known_gaps']) if stage['known_gaps'] else 'none'}",
                "",
            ]
        )
    lines.append("## Surfaced Modules")
    for module in modules:
        entry = module_entries[module["module_id"]]
        lines.extend(
            [
                f"### {entry['display_name']} (`{entry['module_id']}`)",
                f"- runtime_tier: `{entry['runtime_tier']}`",
                f"- runtime_truth_status: `{entry['runtime_truth_status']}`",
                f"- bounded_context: `{module.get('bounded_context')}`",
                f"- entrypoint_files: {', '.join(f'`{path}`' for path in entry['entrypoint_files'])}",
                f"- canonical_runtime_files: {', '.join(f'`{path}`' for path in entry['canonical_runtime_files'])}",
                f"- prompt_ownership: {entry['prompt_ownership_summary']}",
                f"- ui_surfaces: {', '.join(f'`{path}`' for path in entry['ui_surfaces']) if entry['ui_surfaces'] else 'none'}",
                f"- api_surfaces: {', '.join(f'`{path}`' for path in entry['api_surfaces']) if entry['api_surfaces'] else 'none'}",
                f"- tests: {', '.join(f'`{path}`' for path in entry['tests']) if entry['tests'] else 'none'}",
                f"- docker_runtime_roots: {', '.join(f'`{path}`' for path in entry['docker_runtime_roots']) if entry['docker_runtime_roots'] else 'none'}",
                f"- known_gaps: {', '.join(entry['known_gaps']) if entry['known_gaps'] else 'none'}",
                "",
            ]
        )
    return "\n".join(lines) + "\n"


def _code_prompt_map_payload(modules: list[dict[str, Any]]) -> dict[str, Any]:
    entries = []
    for module in modules:
        module_id = module["module_id"]
        enrichment = MODULE_ENRICHMENTS[module_id]
        entrypoint_files = sorted(
            dict.fromkeys(
                path
                for process in module.get("process_entrypoints", [])
                for group in ("frontend_entrypoints", "api_entrypoints", "service_entrypoints", "prompt_entrypoints")
                for path in process.get(group, [])
            )
        )
        if not entrypoint_files:
            entrypoint_files = sorted(
                dict.fromkeys(
                    module.get("owner_paths", [])[:4]
                    + module.get("api_surfaces", [])[:2]
                    + module.get("ui_surfaces", [])[:2]
                )
            )
        prompt_assets = _runtime_prompt_assets(module)
        entry = {
            "module_id": module_id,
            "display_name": enrichment["display_name"],
            "runtime_tier": enrichment["runtime_tier"],
            "runtime_truth_status": enrichment["runtime_truth_status"],
            "entrypoint_files": entrypoint_files,
            "canonical_runtime_files": sorted(dict.fromkeys(module.get("runtime_paths", []))),
            "prompt_assets": prompt_assets,
            "prompt_ownership_summary": module.get("prompt_ownership", {}).get("kind", "explicit_none"),
            "ui_surfaces": sorted(dict.fromkeys(module.get("ui_surfaces", []))),
            "api_surfaces": sorted(dict.fromkeys(module.get("api_surfaces", []))),
            "tests": sorted(dict.fromkeys(module.get("test_refs", []))),
            "docker_runtime_roots": enrichment["docker_runtime_roots"],
            "known_gaps": module.get("known_gaps", []),
        }
        entries.append(entry)
    return {
        "schema": "novel_system_module_code_prompt_map_v1",
        "generated_at_utc": _utcnow(),
        "module_count": len(entries),
        "modules": entries,
    }


def _merge_registry() -> dict[str, Any]:
    registry = _load_json(REGISTRY_PATH)
    modules = registry["modules"]
    for module in modules:
        module_id = module["module_id"]
        enrichment = MODULE_ENRICHMENTS[module_id]
        module["display_name"] = enrichment["display_name"]
        module["runtime_tier"] = enrichment["runtime_tier"]
        module["runtime_truth_status"] = enrichment["runtime_truth_status"]
        module["purpose"] = enrichment["purpose"]
        module["docker_runtime_roots"] = enrichment["docker_runtime_roots"]
        for source_field, extra_field in (
            ("owner_paths", "owner_paths_add"),
            ("runtime_paths", "runtime_paths_add"),
            ("public_contract_refs", "public_contract_refs_add"),
            ("ui_surfaces", "ui_surfaces_add"),
            ("api_surfaces", "api_surfaces_add"),
            ("test_refs", "test_refs_add"),
        ):
            existing = list(module.get(source_field, []))
            extra = enrichment.get(extra_field, [])
            module[source_field] = sorted(dict.fromkeys(existing + extra))
        if enrichment.get("process_entrypoints"):
            module["process_entrypoints"] = enrichment["process_entrypoints"]
        if enrichment.get("prompt_ownership"):
            module["prompt_ownership"] = enrichment["prompt_ownership"]
        if module_id == "ns.data_ingest":
            module["prompt_assets"] = [
                {
                    "asset_id": "runtime.prompt.extraction",
                    "kind": "runtime_prompt_blueprint",
                    "source_path": "backend/prompts/extraction.md",
                    "resolved_via": "backend/app/services/ingest/novel_decomp_engine.py",
                    "consumed_from": "backend/app/services/ingest/decomp_to_rag_adapter.py",
                },
                {
                    "asset_id": "runtime.prompt.character_extraction",
                    "kind": "runtime_prompt_blueprint",
                    "source_path": "backend/prompts/character_extraction.md",
                    "resolved_via": "backend/app/services/ingest/novel_decomp_engine.py",
                    "consumed_from": "backend/app/services/chapter_ingest_service.py",
                },
            ]
        module["known_gaps"] = enrichment.get("known_gaps", module.get("known_gaps", []))
        module["last_validated_at"] = _utcnow()
    registry["generated_at_utc"] = _utcnow()
    registry["registry_upgrade_reason"] = "mainrepo_convergence_runtime_truth"
    registry["source_candidate_ref"] = str(REGISTRY_CANDIDATE_SNAPSHOT_PATH.relative_to(REPO_ROOT))
    registry["source_authoritative_ref"] = str(REGISTRY_AUTHORITATIVE_SNAPSHOT_PATH.relative_to(REPO_ROOT))
    registry["source_registry_ref"] = "docs/ssot/novel_system_module_registry_v4.json"
    if "memory_domain_uplift" in registry:
        registry["memory_domain_uplift"]["source_truth_refs"] = [
            str(WORLDBOOK_QA_SNAPSHOT_PATH.relative_to(REPO_ROOT)),
            str(CHARACTER_QA_SNAPSHOT_PATH.relative_to(REPO_ROOT)),
        ]
    return registry


def _update_active_pointer() -> dict[str, Any]:
    pointer = _load_json(ACTIVE_POINTER_PATH)
    pointer["generated_at_utc"] = _utcnow()
    pointer["active_registry_version"] = "v4"
    pointer["active_registry_path"] = "docs/ssot/novel_system_module_registry_v4.json"
    pointer["source_local_registry_ref"] = str(REGISTRY_AUTHORITATIVE_SNAPSHOT_PATH.relative_to(REPO_ROOT))
    pointer["active_registry_sha256"] = _sha256(REGISTRY_PATH)
    return pointer


def _update_prompt_classification() -> None:
    content = PROMPT_CLASSIFICATION_PATH.read_text()
    if "## Source of Truth" in content:
        return
    insert = "\n## Source of Truth\nThis document is a derived narrative layer. Runtime truth is frozen first in:\n- `docs/ssot/novel_system_runtime_prompt_locator_v1.json`\n- `docs/ssot/novel_system_runtime_docker_truth_v1.json`\n\nUse this file for human-readable classification, not as the canonical machine-readable prompt inventory.\n"
    content = content.replace("## 1. Runtime Canonical Prompt Assets", insert + "\n## 1. Runtime Canonical Prompt Assets", 1)
    PROMPT_CLASSIFICATION_PATH.write_text(content)


def generate() -> None:
    if not FAMILY_GRAPH_SNAPSHOT_PATH.exists() and (PLANE_AUDIT_ROOT / "latest_blueprint_family_graph_v13.json").exists():
        _write_json(FAMILY_GRAPH_SNAPSHOT_PATH, _load_json(PLANE_AUDIT_ROOT / "latest_blueprint_family_graph_v13.json"))
    if not PROGRESS_SNAPSHOT_PATH.exists() and (PLANE_AUDIT_ROOT / "latest_blueprint_progress_v12_snapshot_v1.json").exists():
        _write_json(PROGRESS_SNAPSHOT_PATH, _load_json(PLANE_AUDIT_ROOT / "latest_blueprint_progress_v12_snapshot_v1.json"))
    if not REGISTRY_AUTHORITATIVE_SNAPSHOT_PATH.exists() and (PLANE_AUDIT_ROOT / "novel_system_module_registry_authoritative_v4.json").exists():
        _write_json(REGISTRY_AUTHORITATIVE_SNAPSHOT_PATH, _load_json(PLANE_AUDIT_ROOT / "novel_system_module_registry_authoritative_v4.json"))
    if not REGISTRY_CANDIDATE_SNAPSHOT_PATH.exists() and (PLANE_AUDIT_ROOT / "novel_system_module_registry_candidate_v2.json").exists():
        _write_json(REGISTRY_CANDIDATE_SNAPSHOT_PATH, _load_json(PLANE_AUDIT_ROOT / "novel_system_module_registry_candidate_v2.json"))
    if not WORLDBOOK_QA_SNAPSHOT_PATH.exists() and (PLANE_AUDIT_ROOT / "worldbook_surfacing_unblocker_qa_report_v1.json").exists():
        _write_json(WORLDBOOK_QA_SNAPSHOT_PATH, _load_json(PLANE_AUDIT_ROOT / "worldbook_surfacing_unblocker_qa_report_v1.json"))
    if not CHARACTER_QA_SNAPSHOT_PATH.exists() and (PLANE_AUDIT_ROOT / "character_surfacing_unblocker_qa_report_v1.json").exists():
        _write_json(CHARACTER_QA_SNAPSHOT_PATH, _load_json(PLANE_AUDIT_ROOT / "character_surfacing_unblocker_qa_report_v1.json"))

    registry = _merge_registry()
    _write_json(REGISTRY_PATH, registry)

    active_pointer = _update_active_pointer()
    _write_json(ACTIVE_POINTER_PATH, active_pointer)

    code_prompt_map = _code_prompt_map_payload(registry["modules"])
    _write_json(CODE_PROMPT_MAP_PATH, code_prompt_map)

    docker_truth = _compose_truth()
    _write_json(DOCKER_TRUTH_JSON_PATH, docker_truth)
    DOCKER_TRUTH_MD_PATH.write_text(_docker_truth_markdown(docker_truth))

    taskmap = _build_taskmap(_load_json(FAMILY_GRAPH_SNAPSHOT_PATH)["rows"], {m["module_id"]: m for m in registry["modules"]})
    _write_json(TASKMAP_JSON_PATH, taskmap)
    TASKMAP_MD_PATH.write_text(_taskmap_markdown(taskmap))

    ATLAS_PATH.write_text(_atlas_markdown(registry["modules"], code_prompt_map))
    LEGACY_MATRIX_PATH.write_text(_legacy_matrix_markdown())
    _update_prompt_classification()


if __name__ == "__main__":
    generate()
