from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from textwrap import dedent
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]
CODEX_HOME = Path.home() / ".codex"
SKILLS_ROOT = CODEX_HOME / "skills"

CHANGE_ID = "establish-novel-system-review-skills"
CHANGE_ROOT = REPO_ROOT / "openspec" / "changes" / CHANGE_ID
CHANGE_SPEC_ROOT = CHANGE_ROOT / "specs" / "skill_ladder"

ATLAS_PATH = "docs/arch/novel_system_architecture_atlas_v1.md"
FULL_BLUEPRINT_PATH = "docs/arch/novel_system_full_landscape_blueprint_v1.md"
CAPABILITY_LANDSCAPE_PATH = "docs/ssot/novel_system_capability_landscape_v1.json"
TASKMAP_JSON_PATH = "docs/taskmaps/novel_system_expanded_taskmap_v1.json"
TASKMAP_MD_PATH = "docs/taskmaps/novel_system_expanded_taskmap_v1.md"
CODE_PROMPT_MAP_PATH = "docs/ssot/novel_system_module_code_prompt_map_v1.json"
DOCKER_TRUTH_JSON_PATH = "docs/ssot/novel_system_runtime_docker_truth_v1.json"
DOCKER_TRUTH_MD_PATH = "docs/arch/novel_system_runtime_docker_truth_v1.md"
LEGACY_MATRIX_PATH = "docs/arch/novel_system_legacy_deprecation_matrix_v1.md"

SKILL_CATALOG_PATH = REPO_ROOT / "docs/ssot/novel_system_skill_catalog_v1.json"
USAGE_MATRIX_PATH = REPO_ROOT / "docs/arch/novel_system_skill_usage_matrix_v1.md"
REPORT_CONTRACT_PATH = REPO_ROOT / "docs/ssot/novel_system_skill_report_contract_v1.json"
MODE_CONTRACT_PATH = REPO_ROOT / "docs/ssot/novel_system_skill_mode_contract_v1.json"


def utcnow() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rel(path: str) -> str:
    return str((REPO_ROOT / path).resolve())


ALL_SURFACED_MODULES = [
    "ns.writingdesk",
    "ns.orchestrator",
    "ns.prompt_engine",
    "ns.story_engine",
    "ns.evaluator",
    "ns.worldbook",
    "ns.character",
    "ns.data_ingest",
    "ns.template",
    "ns.dbqa",
    "ns.debug_observability",
    "ns.governance_multichat",
]

PROMPT_HEAVY_MODULES = [
    "ns.writingdesk",
    "ns.prompt_engine",
    "ns.story_engine",
    "ns.evaluator",
    "ns.data_ingest",
]

RUNTIME_CHAIN_MODULES = [
    "ns.writingdesk",
    "ns.orchestrator",
    "ns.prompt_engine",
    "ns.story_engine",
    "ns.evaluator",
]


@dataclass(frozen=True)
class SkillDef:
    skill_id: str
    display_name: str
    short_description: str
    layer: str
    family_id: str
    primary_wave: str
    purpose: str
    description: str
    recommended_trigger: str
    do_not_use_when: list[str]
    inputs: list[str]
    primary_repo_sources: list[str]
    outputs: list[str]
    preconditions: list[str]
    failure_modes: list[str]
    paired_generic_skills: list[str]
    delegation_boundary: str
    target_modules: list[str]
    fixture_cases: list[str]
    status_shape: list[str]
    mode_gate: str
    use_before: list[str]


SKILLS: list[SkillDef] = [
    SkillDef(
        skill_id="novel-system-repo-truth-scanner",
        display_name="Novel Repo Truth",
        short_description="Inventory repo truth and gaps",
        layer="L1",
        family_id="NS-SKILL-REPO-TRUTH-SCANNER-001",
        primary_wave="Wave B",
        purpose="Inventory the Novel System main repo without guessing which code, prompts, docs, tests, and legacy roots exist.",
        description="Use when you need a cold-start inventory of Novel System code roots, prompt roots, docs, tests, adjunct capabilities, or legacy signals before making architecture or taskmap claims.",
        recommended_trigger="Use $novel-system-repo-truth-scanner before claiming what exists in the Novel System repo.",
        do_not_use_when=[
            "You already have a current repo truth scan and only need caller/callee graph detail.",
            "You are judging narrative quality rather than repository structure.",
        ],
        inputs=["repo_root", "optional module filter", "optional path prefix filter"],
        primary_repo_sources=[
            ATLAS_PATH,
            FULL_BLUEPRINT_PATH,
            CAPABILITY_LANDSCAPE_PATH,
            CODE_PROMPT_MAP_PATH,
            TASKMAP_JSON_PATH,
        ],
        outputs=["repo_truth_scan_v1"],
        preconditions=["Novel System main repo path resolves locally or via synced shadow mirror."],
        failure_modes=[
            "Stale or missing repo mirror",
            "Unclassified paths exceed acceptable threshold",
            "Shadow repo diverges from active product repo",
        ],
        paired_generic_skills=["gitnexus-exploring", "gitnexus-impact-analysis"],
        delegation_boundary="May use GitNexus for structural lookup, but repo truth classification, module ownership verdicts, and legacy signal labeling stay inside this skill.",
        target_modules=ALL_SURFACED_MODULES,
        fixture_cases=[
            "Detect ns.dbqa as surfaced/proven with runtime code and no prompt ownership.",
            "Detect adjunct capabilities like Chat Assistant and Resource Planner from real repo paths.",
            "Report docs/module_maps and old taskmaps as legacy signals, not primary truth.",
        ],
        status_shape=["proven", "partial", "unproven", "conflicted"],
        mode_gate="authoritative after Wave B release criteria pass",
        use_before=[
            "architecture claims",
            "module coverage claims",
            "taskmap ownership changes",
        ],
    ),
    SkillDef(
        skill_id="novel-system-prompt-reality-checker",
        display_name="Novel Prompt Reality",
        short_description="Check prompt truth vs consume paths",
        layer="L1",
        family_id="NS-SKILL-PROMPT-REALITY-CHECKER-001",
        primary_wave="Wave B",
        purpose="Compare declared prompt truth with actual static consume paths and reference-only classifications.",
        description="Use when you need to verify which prompts and hotcore assets are canonical, consumed, reference-only, or drifting between docs, code, and Docker truth.",
        recommended_trigger="Use $novel-system-prompt-reality-checker before saying a prompt asset is canonical or runtime-consumed.",
        do_not_use_when=[
            "You need stage-level prompt tracing across the pipeline; use Prompt Usage Tracer instead.",
            "You only need a narrative quality opinion with no prompt-governance claim.",
        ],
        inputs=["repo_root", "optional asset paths", "optional module filter"],
        primary_repo_sources=[
            CODE_PROMPT_MAP_PATH,
            FULL_BLUEPRINT_PATH,
            DOCKER_TRUTH_JSON_PATH,
            "docs/ssot/novel_system_runtime_prompt_locator_v1.json",
            "docs/ssot/prompt_asset_classification_v1.md",
        ],
        outputs=["prompt_reality_report_v1"],
        preconditions=["Prompt locator and code/prompt map are present."],
        failure_modes=[
            "Declared canonical asset is not consumed anywhere",
            "Consumed asset is not declared in prompt truth docs",
            "backend/prompts/220个 drift away from reference_only classification",
        ],
        paired_generic_skills=["gitnexus-exploring"],
        delegation_boundary="May use GitNexus for search and reference discovery, but the canonical/reference-only/runtime-consumed verdict must be produced by this skill.",
        target_modules=PROMPT_HEAVY_MODULES,
        fixture_cases=[
            "Keep backend/prompts/220个/* in reference_only.",
            "Recognize outline.md + knowledge_hot_core/outline as outline-generation canonical assets.",
            "Recognize writing.md + screenwriting.md + scene/technique hotcore as main prose assets.",
        ],
        status_shape=["used", "declared_only", "unknown", "conflicted"],
        mode_gate="authoritative after Wave B release criteria pass",
        use_before=[
            "prompt governance changes",
            "prompt-root refactors",
            "anti-AI-taste prompt claims",
        ],
    ),
    SkillDef(
        skill_id="novel-system-docker-truth-auditor",
        display_name="Novel Docker Truth",
        short_description="Audit compose, image, and runtime truth",
        layer="L1",
        family_id="NS-SKILL-DOCKER-TRUTH-AUDITOR-001",
        primary_wave="Wave B",
        purpose="Audit compose, Dockerfile, image, container, mounts, prompt roots, and graph closure against Novel System Docker truth.",
        description="Use when you need to verify whether repo runtime assumptions actually match Docker compose, image, container, mounts, prompt roots, hotcore roots, and default service graph.",
        recommended_trigger="Use $novel-system-docker-truth-auditor before making any Docker or runtime-environment claim.",
        do_not_use_when=[
            "You only need code graph exploration with no container/runtime contract claim.",
            "You need browser/UI truth instead of deploy/runtime truth.",
        ],
        inputs=["repo_root", "optional compose path", "optional image tag"],
        primary_repo_sources=[
            DOCKER_TRUTH_JSON_PATH,
            DOCKER_TRUTH_MD_PATH,
            "deploy/docker-compose.yml",
            "deploy/Dockerfile",
            "scripts/tools/check_novel_system_docker_prompt_parity_v1.py",
        ],
        outputs=["docker_truth_audit_v1"],
        preconditions=["Docker truth docs exist and docker compose config is readable."],
        failure_modes=[
            "Default graph does not close around app + db",
            "Prompt or hotcore roots drift between repo and image",
            "DB provider contract drifts away from MySQL default",
        ],
        paired_generic_skills=[],
        delegation_boundary="May shell out to docker/docker compose for evidence, but must not delegate runtime contract verdicts to unrelated generic skills.",
        target_modules=RUNTIME_CHAIN_MODULES + ["ns.dbqa", "ns.data_ingest"],
        fixture_cases=[
            "Keep default graph at app + db with MySQL contract.",
            "Detect prompt_root_contract=/app/prompts and hotcore_root_contract=/app/knowledge_hot_core.",
            "Flag image or container drift from repo prompt truth.",
        ],
        status_shape=["pass", "drift", "blocked", "conflicted"],
        mode_gate="authoritative after Wave B release criteria pass",
        use_before=[
            "deploy claims",
            "runtime canonical prompt claims",
            "image parity claims",
        ],
    ),
    SkillDef(
        skill_id="novel-system-module-reverse-index-fixer",
        display_name="Novel Module Index",
        short_description="Resolve module and path ownership",
        layer="L1",
        family_id="NS-SKILL-MODULE-REVERSE-INDEX-FIXER-001",
        primary_wave="Wave B",
        purpose="Wrap the repaired module locator so module->path and path->module lookups are consistent and alias-safe.",
        description="Use when you need trusted module lookup, reverse path lookup, prompt ownership lookup, or alias-safe module navigation in the Novel System repo.",
        recommended_trigger="Use $novel-system-module-reverse-index-fixer when a file, prompt, or test must be mapped to its owning module.",
        do_not_use_when=[
            "Locator core has not passed its dedicated release gate.",
            "You only need a broad repo inventory rather than precise ownership mapping.",
        ],
        inputs=["--module <id>", "--path <file>", "--format json|md"],
        primary_repo_sources=[
            CODE_PROMPT_MAP_PATH,
            ATLAS_PATH,
            "scripts/tools/ns_module_locator_v1.py",
            "backend/tests/test_ns_module_locator_v1.py",
        ],
        outputs=["module_reverse_index_report_v1"],
        preconditions=["Locator core fix family is QA-green.", "Code/prompt map exists."],
        failure_modes=[
            "Alias mismatch such as old names resolving to no module",
            "Path reverse lookup missing test or contract ownership",
            "Prompt path resolves to no module",
        ],
        paired_generic_skills=["gitnexus-exploring"],
        delegation_boundary="May use GitNexus for supporting path discovery, but locator decisions, alias migration, and ownership confidence stay local to the repaired locator.",
        target_modules=ALL_SURFACED_MODULES,
        fixture_cases=[
            "Resolve --module ns.dbqa.",
            "Resolve --path backend/app/services/ingest/novel_decomp_engine.py -> ns.data_ingest:novel_decomp.",
            "Resolve prompt paths like backend/prompts/writing.md back to ns.prompt_engine.",
        ],
        status_shape=["resolved", "partial", "missing", "conflicted"],
        mode_gate="authoritative after NS-LOCATOR-CORE-FIX-001 QA passes",
        use_before=[
            "module ownership claims",
            "reverse lookup debugging",
            "taskmap owner repair",
        ],
    ),
    SkillDef(
        skill_id="novel-system-pipeline-link-verifier",
        display_name="Novel Pipeline Links",
        short_description="Verify end-to-end chain linkage",
        layer="L2",
        family_id="NS-SKILL-PIPELINE-LINK-VERIFIER-001",
        primary_wave="Wave C",
        purpose="Verify whether a capability is actually linked across route, service, prompt, and test hops rather than merely existing as isolated code.",
        description="Use when you need to prove or deny that a Novel System chain is really connected across UI, API, service, prompt, and verification hops.",
        recommended_trigger="Use $novel-system-pipeline-link-verifier before claiming a runtime chain is connected end to end.",
        do_not_use_when=[
            "L1 repo truth or locator truth is still red.",
            "You only need a static list of files rather than link proof.",
        ],
        inputs=["target chain name", "optional source path", "optional target path"],
        primary_repo_sources=[
            ATLAS_PATH,
            FULL_BLUEPRINT_PATH,
            TASKMAP_JSON_PATH,
            CODE_PROMPT_MAP_PATH,
        ],
        outputs=["pipeline_link_report_v1"],
        preconditions=["Relevant L1 reports for repo truth, locator, and prompt reality are green enough."],
        failure_modes=[
            "Missing API or import hop",
            "Prompt stage exists but has no downstream consume path",
            "Frontend entry exists with no service proof",
        ],
        paired_generic_skills=["gitnexus-exploring", "gitnexus-impact-analysis"],
        delegation_boundary="May use GitNexus for imports/calls/impact evidence, but proven/partial/unproven chain verdicts must be synthesized here from Novel System-specific hop requirements.",
        target_modules=["ns.data_ingest", "ns.writingdesk", "ns.orchestrator", "ns.prompt_engine", "ns.story_engine", "ns.evaluator"],
        fixture_cases=[
            "Keep ns.data_ingest:novel_decomp partial until import/API proof exists.",
            "Prove the WritingDesk -> Orchestrator -> PromptEngine -> StoryEngine -> Evaluator spine as the mainline.",
        ],
        status_shape=["proven", "partial", "unproven", "blocked"],
        mode_gate="advisory until all required L1 reports are green for the target domain",
        use_before=[
            "runtime chain claims",
            "product iteration planning",
            "gap triage for novel_decomp",
        ],
    ),
    SkillDef(
        skill_id="novel-system-taskmap-consistency-checker",
        display_name="Novel TaskMap Truth",
        short_description="Check taskmap against repo truth",
        layer="L2",
        family_id="NS-SKILL-TASKMAP-CONSISTENCY-CHECKER-001",
        primary_wave="Wave C",
        purpose="Check that expanded taskmap entries still match code, evidence status, runtime truth, and legacy displacement.",
        description="Use when you need to validate whether the Novel System expanded taskmap still matches real code, evidence, runtime gaps, and legacy displacement.",
        recommended_trigger="Use $novel-system-taskmap-consistency-checker before trusting or editing the expanded taskmap.",
        do_not_use_when=[
            "The taskmap is not the object of analysis.",
            "Repo truth and locator truth are not available yet.",
        ],
        inputs=["taskmap path", "optional module or task filter"],
        primary_repo_sources=[
            TASKMAP_JSON_PATH,
            TASKMAP_MD_PATH,
            CODE_PROMPT_MAP_PATH,
            CAPABILITY_LANDSCAPE_PATH,
        ],
        outputs=["taskmap_consistency_report_v1"],
        preconditions=["Repo truth and module index reports exist."],
        failure_modes=[
            "Task has no matching code or owner mapping",
            "Status is stale relative to evidence or runtime truth",
            "Legacy-superseded task is still presented as active work",
        ],
        paired_generic_skills=["gitnexus-exploring"],
        delegation_boundary="May use GitNexus for evidence gathering on owning files, but the taskmap bucket/status/readiness verdict remains inside this skill.",
        target_modules=ALL_SURFACED_MODULES,
        fixture_cases=[
            "Preserve ns.dbqa under manual_product_iteration/product-track lineage.",
            "Keep runtime_blocking_gaps distinct from manual_policy_held_residue.",
        ],
        status_shape=["consistent", "stale", "broken", "blocked"],
        mode_gate="advisory until all L1 families are QA-green; authoritative after that",
        use_before=[
            "task planning",
            "backlog cleanup",
            "runtime gap prioritization",
        ],
    ),
    SkillDef(
        skill_id="novel-system-legacy-dependency-detector",
        display_name="Novel Legacy Drift",
        short_description="Find false-deprecated dependencies",
        layer="L2",
        family_id="NS-SKILL-LEGACY-DEPENDENCY-DETECTOR-001",
        primary_wave="Wave C",
        purpose="Detect legacy files or scripts that are declared deprecated but still consumed by live paths.",
        description="Use when you need to discover whether deprecated taskmaps, module maps, dispatch scripts, or plane_import references are still consumed by live Novel System paths.",
        recommended_trigger="Use $novel-system-legacy-dependency-detector before claiming a legacy input has been fully retired.",
        do_not_use_when=[
            "You only need to list legacy files without checking active consumers.",
            "Replacement sources are not yet defined in the legacy matrix.",
        ],
        inputs=["legacy item filter", "optional repo path scope"],
        primary_repo_sources=[
            LEGACY_MATRIX_PATH,
            FULL_BLUEPRINT_PATH,
            TASKMAP_JSON_PATH,
            "docs/module_maps",
        ],
        outputs=["legacy_dependency_report_v1"],
        preconditions=["Legacy deprecation matrix exists."],
        failure_modes=[
            "Deprecated file still referenced by active taskmap or script",
            "Replacement source missing for a live legacy consumer",
            "plane_import still treated as primary navigation in product docs",
        ],
        paired_generic_skills=["gitnexus-exploring"],
        delegation_boundary="May use search or GitNexus to locate references, but replacement-present and removal-readiness verdicts stay local to the legacy matrix rules.",
        target_modules=["ns.governance_multichat", "ns.debug_observability"],
        fixture_cases=[
            "Detect docs/module_maps/* as non-authoritative historical input.",
            "Flag old taskmaps or dispatch references if they still have active consumers.",
        ],
        status_shape=["active_consumer_found", "replacement_ready", "retired", "blocked"],
        mode_gate="advisory until all L1 families are QA-green; authoritative after that",
        use_before=[
            "legacy cleanup",
            "cutover readiness claims",
            "doc navigation cleanup",
        ],
    ),
    SkillDef(
        skill_id="novel-system-prompt-usage-tracer",
        display_name="Novel Prompt Usage",
        short_description="Trace stage-level prompt usage",
        layer="L2",
        family_id="NS-SKILL-PROMPT-USAGE-TRACER-001",
        primary_wave="Wave C",
        purpose="Trace which prompt or hotcore asset is used by which stage and runtime surface.",
        description="Use when you need stage-level proof of where outline, writing, evaluation, golden-lines, or hotcore assets are consumed in the Novel System pipeline.",
        recommended_trigger="Use $novel-system-prompt-usage-tracer when declared prompt truth is not enough and you need stage-level usage evidence.",
        do_not_use_when=[
            "You only need canonical/reference-only classification without usage tracing.",
            "Lower-layer prompt reality or module index truth is unresolved.",
        ],
        inputs=["asset paths or stage names", "optional module filter"],
        primary_repo_sources=[
            CODE_PROMPT_MAP_PATH,
            FULL_BLUEPRINT_PATH,
            ATLAS_PATH,
            DOCKER_TRUTH_JSON_PATH,
        ],
        outputs=["prompt_usage_trace_v1"],
        preconditions=["Prompt reality and module index reports are green enough."],
        failure_modes=[
            "Asset is declared but never reaches a stage",
            "Unexpected old asset still consumed",
            "Docker/runtime root causes stage drift",
        ],
        paired_generic_skills=["gitnexus-exploring"],
        delegation_boundary="May use GitNexus for static call/import support, but stage assignment, runtime status, and docker_status judgments stay inside this tracer.",
        target_modules=PROMPT_HEAVY_MODULES,
        fixture_cases=[
            "Trace outline.md + knowledge_hot_core/outline to outline generation.",
            "Trace writing.md/screenwriting.md and scene/technique hotcore to main prose drafting.",
            "Trace golden_lines/hooks_top3/skill_tree + revision hotcore to evaluator/revision pressure.",
        ],
        status_shape=["used", "declared_only", "unknown", "docker_mismatch"],
        mode_gate="advisory until all L1 families are QA-green; authoritative after that",
        use_before=[
            "prompt refactors",
            "anti-AI-taste claims",
            "stage-level governance review",
        ],
    ),
    SkillDef(
        skill_id="novel-system-narrative-quality-evaluator",
        display_name="Novel Narrative Signals",
        short_description="Emit evidence-bound quality signals",
        layer="L3",
        family_id="NS-SKILL-NARRATIVE-QUALITY-EVALUATOR-001",
        primary_wave="Wave D",
        purpose="Produce evidence-bound narrative quality signals around hook, pacing, conflict, coherence, and AI-residue pressure.",
        description="Use when you need evidence-bound narrative quality signals for generated novel content after lower-layer truth is green enough.",
        recommended_trigger="Use $novel-system-narrative-quality-evaluator only after lower-layer truth is green and you need revision-oriented quality signals.",
        do_not_use_when=[
            "Docker truth, prompt truth, or pipeline truth is unresolved.",
            "You need final artistic judgment instead of evidence-bound quality signals.",
        ],
        inputs=["text sample", "optional outline/context bundle", "optional evaluator config"],
        primary_repo_sources=[
            FULL_BLUEPRINT_PATH,
            CODE_PROMPT_MAP_PATH,
            CAPABILITY_LANDSCAPE_PATH,
        ],
        outputs=["narrative_quality_eval_v1"],
        preconditions=["Target domain truth is not unproven/conflicted.", "Relevant L1/L2 reports are green."],
        failure_modes=[
            "Missing lower-layer evidence",
            "Trying to score content from an unresolved chain",
            "Prompt/runtime drift invalidates content judgment",
        ],
        paired_generic_skills=[],
        delegation_boundary="May read lower-layer reports and evaluator assets, but must not invent evidence or overrule unresolved lower-layer truth.",
        target_modules=["ns.evaluator", "ns.prompt_engine", "ns.story_engine", "ns.writingdesk"],
        fixture_cases=[
            "Signal AI-residue pressure from golden_lines/hooks_top3/skill_tree context.",
            "Refuse authoritative use when underlying chain truth is red.",
        ],
        status_shape=["signal_ready", "blocked", "partial_evidence"],
        mode_gate="blocked by default; advisory signal-first only after L1/L2 truth is green",
        use_before=[
            "revision planning",
            "quality triage",
            "go/no-go content review",
        ],
    ),
    SkillDef(
        skill_id="novel-system-story-pipeline-simulator",
        display_name="Novel Pipeline Simulator",
        short_description="Simulate story-chain stage payloads",
        layer="L3",
        family_id="NS-SKILL-STORY-PIPELINE-SIMULATOR-001",
        primary_wave="Wave D",
        purpose="Simulate the WritingDesk->Orchestrator->PromptEngine->StoryEngine->Evaluator chain with stage snapshots and broken-hop detection.",
        description="Use when you need to simulate the main story pipeline stage by stage without relying on full UI execution.",
        recommended_trigger="Use $novel-system-story-pipeline-simulator to test whether the main writing spine can hand off clean stage payloads.",
        do_not_use_when=[
            "Lower-layer pipeline truth is unresolved.",
            "You need browser/UI truth rather than stage simulation.",
        ],
        inputs=["minimum author request payload", "optional module or stage subset"],
        primary_repo_sources=[
            ATLAS_PATH,
            FULL_BLUEPRINT_PATH,
            CODE_PROMPT_MAP_PATH,
            TASKMAP_JSON_PATH,
        ],
        outputs=["story_pipeline_simulation_v1"],
        preconditions=["Pipeline Link Verifier is green enough for the target chain."],
        failure_modes=[
            "Broken hop in stage handoff",
            "Missing payload fields for downstream stage",
            "Simulation relies on unproven runtime chain",
        ],
        paired_generic_skills=[],
        delegation_boundary="May use lower-layer reports and repo truth, but must not pretend to validate UI/browser flows or final narrative quality.",
        target_modules=RUNTIME_CHAIN_MODULES,
        fixture_cases=[
            "Simulate WritingDesk mainline stage snapshots.",
            "Flag broken hops and runtime blocking gaps instead of inventing missing payloads.",
        ],
        status_shape=["simulated", "broken_hop", "blocked"],
        mode_gate="blocked by default; advisory signal-first only after L1/L2 truth is green",
        use_before=[
            "story pipeline debugging",
            "handoff gap triage",
            "pre-UI flow validation",
        ],
    ),
    SkillDef(
        skill_id="novel-system-context-drift-detector",
        display_name="Novel Context Drift",
        short_description="Detect cross-stage context drift",
        layer="L3",
        family_id="NS-SKILL-CONTEXT-DRIFT-DETECTOR-001",
        primary_wave="Wave D",
        purpose="Detect context drift across outline, prompts, worldbook, character context, story output, and evaluator outcomes.",
        description="Use when you suspect the Novel System chain is semantically drifting across outline, prompt intent, story output, worldbook, character, or evaluator stages.",
        recommended_trigger="Use $novel-system-context-drift-detector only when lower-layer truth is green and you need signal-level drift detection.",
        do_not_use_when=[
            "Prompt truth or pipeline truth is unresolved.",
            "You need evidence creation rather than drift comparison.",
        ],
        inputs=["outline", "story output", "optional worldbook/character/evaluator bundle"],
        primary_repo_sources=[
            FULL_BLUEPRINT_PATH,
            ATLAS_PATH,
            CODE_PROMPT_MAP_PATH,
            TASKMAP_JSON_PATH,
        ],
        outputs=["context_drift_report_v1"],
        preconditions=["Prompt usage and pipeline link truth are green enough for the target chain."],
        failure_modes=[
            "No reliable lower-layer evidence to compare",
            "Drift claim based only on guesswork",
            "Worldbook or character constraints unresolved",
        ],
        paired_generic_skills=[],
        delegation_boundary="May consume lower-layer evidence reports, but must not manufacture missing runtime evidence or replace prompt/pipeline truth checks.",
        target_modules=["ns.story_engine", "ns.prompt_engine", "ns.worldbook", "ns.character", "ns.evaluator"],
        fixture_cases=[
            "Compare outline vs story and prompt intent vs evaluator outcome.",
            "Fail closed when required lower-layer evidence is missing.",
        ],
        status_shape=["drift_signal", "aligned", "blocked"],
        mode_gate="blocked by default; advisory signal-first only after L1/L2 truth is green",
        use_before=[
            "cross-stage debugging",
            "story/evaluator mismatch review",
            "context pack tuning",
        ],
    ),
    SkillDef(
        skill_id="novel-system-multi-agent-audit",
        display_name="Novel Multi-Agent Audit",
        short_description="Synthesize role-bound audit verdicts",
        layer="L3",
        family_id="NS-SKILL-MULTI-AGENT-AUDIT-001",
        primary_wave="Wave D",
        purpose="Synthesize evidence-bound role verdicts across runtime truth, prompt governance, taskmap consistency, docker boundary, and legacy migration.",
        description="Use when you need a role-structured audit summary synthesized from authoritative lower-layer reports, not when you need new evidence.",
        recommended_trigger="Use $novel-system-multi-agent-audit after lower-layer reports exist and you need an architecture-board style synthesis.",
        do_not_use_when=[
            "Lower-layer reports are missing or only advisory where authoritative evidence is required.",
            "You expect the audit to generate new evidence or new truth claims.",
        ],
        inputs=["set of lower-layer reports", "optional target family or module"],
        primary_repo_sources=[
            REPORT_CONTRACT_PATH.relative_to(REPO_ROOT).as_posix(),
            MODE_CONTRACT_PATH.relative_to(REPO_ROOT).as_posix(),
            TASKMAP_JSON_PATH,
            FULL_BLUEPRINT_PATH,
        ],
        outputs=["multi_agent_audit_report_v1"],
        preconditions=["Relevant lower-layer reports exist.", "Wave E hardening gate has promoted authoritative audit use."],
        failure_modes=[
            "Missing evidence bundle for one or more role verdicts",
            "Mixing advisory and authoritative evidence without explicit downgrade",
            "Attempting to invent new evidence in synthesis",
        ],
        paired_generic_skills=[],
        delegation_boundary="May summarize lower-layer reports, but does not generate new evidence and may not use OpenMemory or generic tools to fill evidence gaps.",
        target_modules=ALL_SURFACED_MODULES,
        fixture_cases=[
            "Emit runtime truth, prompt governance, taskmap consistency, docker boundary, and legacy migration verdicts from lower-layer reports only.",
            "Fail closed if evidence inputs are missing.",
        ],
        status_shape=["synthesized", "blocked", "downgraded_to_advisory"],
        mode_gate="blocked in Wave D; authoritative only during Wave E from authoritative lower-layer reports",
        use_before=[
            "release-board style review",
            "cross-skill hardening gate",
            "corrective-card planning",
        ],
    ),
]


def common_report_contract(now: str) -> dict[str, Any]:
    return {
        "schema": "novel_system_skill_report_contract_v1",
        "generated_at_utc": now,
        "top_level_required_fields": [
            "schema",
            "generated_at_utc",
            "repo_root",
            "skill_id",
            "skill_version",
            "target",
            "mode",
            "status",
            "evidence",
            "gaps",
            "recommendations",
            "blocked_reasons",
        ],
        "status_expectation": "Every skill must use a top-level status string compatible with its declared status_shape and must not invent a separate incompatible envelope.",
        "field_notes": {
            "evidence": "Evidence items or concrete proof references. Empty list allowed when blocked.",
            "gaps": "Known missing proof, broken hops, or unresolved truth dependencies.",
            "recommendations": "Actionable next steps only.",
            "blocked_reasons": "Required when mode=blocked_mode or status indicates blocked.",
        },
        "skill_specific_extensions_allowed": True,
        "versioning_rule": "Any breaking change to this contract must create v2 artifacts and may not silently mutate v1.",
    }


def mode_contract(now: str) -> dict[str, Any]:
    return {
        "schema": "novel_system_skill_mode_contract_v1",
        "generated_at_utc": now,
        "modes": {
            "blocked_mode": {
                "allowed_outputs": ["blocked_reasons", "unmet_prerequisites", "recommended_next_steps"],
                "forbidden_outputs": ["gating_verdict", "corrective_cards", "memory_writes", "repo_truth_rewrites"],
            },
            "advisory_mode": {
                "allowed_outputs": ["findings", "signals", "recommendations"],
                "forbidden_outputs": ["release_gate_verdict", "canonical_memory_write", "repo_truth_rewrite"],
            },
            "authoritative_mode": {
                "allowed_outputs": ["gating_verdict", "corrective_card_recommendations", "promotion_eligibility"],
                "forbidden_outputs": ["invented_evidence"],
            },
        },
        "layer_rules": {
            "L1": "May become authoritative once its own release criteria pass.",
            "L2": "Advisory by default; authoritative only when required L1 reports are green for the target domain.",
            "L3": "Blocked by default in v1.1; signal-first/advisory only when lower-layer truth is green, except Multi-Agent Audit which becomes authoritative only during Wave E from authoritative lower-layer reports.",
        },
        "fail_closed_rule": "Any missing lower-layer prerequisite downgrades to blocked_mode rather than soft inference.",
    }


def catalog_payload(now: str) -> dict[str, Any]:
    return {
        "schema": "novel_system_skill_catalog_v1",
        "generated_at_utc": now,
        "change_id": CHANGE_ID,
        "skill_count": len(SKILLS),
        "cross_family_dependency_contract": {
            "spec_unlock_rule": "A downstream family SPEC unlocks from predecessor family QA truth, never from the predecessor parent tracking card.",
            "authoritative_predecessor_artifact": "QA task truth (`QA-<FAMILY_ID>-IMPL-v1` / qa_sealed).",
            "forbidden_unlock_source": "Parent tracking cards or family umbrella metadata without QA truth.",
            "intra_wave_spec_chain_rule": "Within a promoted wave, only the first family SPEC may unlock from prior-wave QA truth alone. Each later family SPEC also depends on the previous family QA in that same wave.",
        },
        "wave_model": {
            "Wave A": ["NS-SKILL-LADDER-OPENSPEC-CONVERGENCE-001", "NS-SKILL-LADDER-COMMON-CONTRACTS-001", "NS-LOCATOR-CORE-FIX-001"],
            "Wave B": [skill.family_id for skill in SKILLS if skill.layer == "L1"],
            "Wave C": [skill.family_id for skill in SKILLS if skill.layer == "L2"],
            "Wave D": [skill.family_id for skill in SKILLS if skill.layer == "L3"],
            "Wave E": ["NS-SKILL-LADDER-RELEASE-HARDENING-001"],
            "Wave F": ["NS-SKILL-LADDER-MEMORY-CANONICALIZATION-001"],
        },
        "shared_memory_policy": "deferred_until_wave_f_after_two_successful_integrated_validation_rounds",
        "main_repo_truth_sources": [
            FULL_BLUEPRINT_PATH,
            CAPABILITY_LANDSCAPE_PATH,
            ATLAS_PATH,
            TASKMAP_JSON_PATH,
            CODE_PROMPT_MAP_PATH,
            DOCKER_TRUTH_JSON_PATH,
            LEGACY_MATRIX_PATH,
        ],
        "skills": [
            {
                "skill_id": skill.skill_id,
                "display_name": skill.display_name,
                "layer": skill.layer,
                "family_id": skill.family_id,
                "primary_wave": skill.primary_wave,
                "purpose": skill.purpose,
                "trigger_conditions": [skill.description],
                "recommended_trigger": skill.recommended_trigger,
                "inputs": skill.inputs,
                "primary_repo_sources": skill.primary_repo_sources,
                "outputs": skill.outputs,
                "preconditions": skill.preconditions,
                "failure_modes": skill.failure_modes,
                "paired_generic_skills": skill.paired_generic_skills,
                "delegation_boundary": skill.delegation_boundary,
                "target_modules": skill.target_modules,
                "fixture_cases": skill.fixture_cases,
                "status_shape": skill.status_shape,
                "mode_gate": skill.mode_gate,
                "do_not_use_when": skill.do_not_use_when,
                "use_before": skill.use_before,
            }
            for skill in SKILLS
        ],
    }


def usage_matrix_md(now: str) -> str:
    lines = [
        "# Novel System Skill Usage Matrix v1",
        "",
        f"Generated at: `{now}`",
        "",
        "This matrix is the operating manual for the 12-skill ladder. It references the active repo truth, not Plane evidence, and keeps release behavior aligned with the phased skill ladder plan.",
        "",
        "Core truth inputs:",
        f"- `{FULL_BLUEPRINT_PATH}`",
        f"- `{CAPABILITY_LANDSCAPE_PATH}`",
        f"- `{ATLAS_PATH}`",
        f"- `{TASKMAP_JSON_PATH}`",
        f"- `{CODE_PROMPT_MAP_PATH}`",
        f"- `{DOCKER_TRUTH_JSON_PATH}`",
        "",
        "## Mode Rules",
        "",
        "- `blocked_mode`: emit only blocked reasons and unmet prerequisites; no verdicts, corrective cards, or memory writes.",
        "- `advisory_mode`: emit findings/signals/recommendations only; cannot gate release or write canonical memory.",
        "- `authoritative_mode`: may emit gating verdicts and corrective-card recommendations, but only under the mode contract.",
        "",
        "## Cross-Family Dependency Rule",
        "",
        "- A downstream family `SPEC-*` card unlocks only from predecessor family QA truth.",
        "- The authoritative predecessor is `QA-<FAMILY_ID>-IMPL-v1` / `qa_sealed`, not the parent tracking card.",
        "- If a generated dependency points at the predecessor parent card instead of QA truth, treat the batch as invalid and regenerate before promotion.",
        "- Within the same promotion wave, `SPEC-*` cards are strictly chained by predecessor QA truth in wave order.",
        "",
        "## Layer Usage",
        "",
        "| Skill | Layer | Wave | Default Mode | Use Before | Do Not Use When |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for skill in SKILLS:
        default_mode = "authoritative" if skill.layer == "L1" else ("advisory" if skill.layer == "L2" else "blocked")
        lines.append(
            f"| `{skill.skill_id}` | `{skill.layer}` | `{skill.primary_wave}` | `{default_mode}` | "
            f"{'; '.join(skill.use_before)} | {'; '.join(skill.do_not_use_when)} |"
        )

    lines.extend(
        [
            "",
            "## Recommended Trigger Sentences",
            "",
        ]
    )
    for skill in SKILLS:
        lines.append(f"- `{skill.skill_id}`: {skill.recommended_trigger}")

    lines.extend(
        [
            "",
            "## Mainline and Prompt Anchors",
            "",
            "The skill ladder must stay aligned with the active runtime spine rather than family names alone:",
            "",
            "1. `ns.writingdesk`",
            "2. `ns.orchestrator`",
            "3. `ns.prompt_engine`",
            "4. `ns.story_engine`",
            "5. `ns.evaluator`",
            "6. `ns.writingdesk` feedback",
            "",
            "Canonical outline assets:",
            "- `backend/prompts/outline.md`",
            "- `knowledge_hot_core/outline/*`",
            "",
            "Canonical prose assets:",
            "- `backend/prompts/writing.md`",
            "- `backend/prompts/screenwriting.md`",
            "- `knowledge_hot_core/scene/*`",
            "- `knowledge_hot_core/technique/*`",
            "",
            "Cross-cutting de-AI-taste pressure assets:",
            "- `backend/prompts/golden_lines.md`",
            "- `backend/prompts/hooks_top3.md`",
            "- `backend/prompts/skill_tree.md`",
            "- `knowledge_hot_core/revision/*`",
            "",
            "Important status anchors for fixtures:",
            "- `ns.data_ingest:novel_decomp` remains a runtime gap / partial chain.",
            "- `ns.dbqa` is surfaced/proven and does not own prompt assets.",
            "- `backend/prompts/220个/*` remains `reference_only`.",
            "- `sandbox` is operational guard infrastructure, not a surfaced product module.",
        ]
    )
    return "\n".join(lines)


def openspec_proposal(now: str) -> str:
    return dedent(
        f"""
        # Change: establish Novel System review skill ladder

        Generated at: `{now}`

        ## Why
        Novel System now has a converged main-repo truth layer, but Codex still lacks a stable, layered review skill system that knows when to inspect repo truth, prompt truth, Docker truth, taskmap truth, and higher-order runtime signals.

        The risk is not "missing more features." The risk is false confidence:
        - L3-style judgment before lower-layer truth is green
        - prompt or Docker claims made from docs rather than runtime evidence
        - taskmap and module ownership drift reappearing because review capability is not systematized

        ## What Changes
        - Add a 12-skill Novel System review ladder split into `L1`, `L2`, and `L3`
        - Add shared mode and report contracts so the skills do not drift into incompatible verdict shapes
        - Add a repo-side skill catalog and usage matrix tied to the active main-repo truth docs
        - Encode the cross-family dependency rule so downstream `SPEC-*` work unlocks from predecessor QA truth rather than parent tracking cards
        - Encode intra-wave SPEC chaining so a promoted wave cannot fan out all of its `SPEC-*` cards at once
        - Publish the skills in a hybrid model: global reusable skill folders plus repo-side OpenSpec and SSOT artifacts
        - Release the skills in phased waves instead of claiming all 12 are authoritative at once

        ## Impact
        - Affected specs: `skill_ladder`
        - Affected code: `scripts/tools/`, `docs/arch/`, `docs/ssot/`, `openspec/changes/`, and global skill folders under `~/.codex/skills`
        - Affected governance: Plane receives a full source-imported 17-family program, but promotion remains phased
        """
    ).strip()


def openspec_design(now: str) -> str:
    return dedent(
        f"""
        # Design: Novel System Skill Ladder v1.1

        Generated at: `{now}`

        ## Context
        The active product truth is the Novel System main repo. Plane remains governance/evidence only. The review system must therefore be repo-first, Docker-aware, and fail-closed whenever lower-layer truth is missing.

        Existing truth anchors:
        - `{FULL_BLUEPRINT_PATH}`
        - `{CAPABILITY_LANDSCAPE_PATH}`
        - `{ATLAS_PATH}`
        - `{TASKMAP_JSON_PATH}`
        - `{CODE_PROMPT_MAP_PATH}`
        - `{DOCKER_TRUTH_JSON_PATH}`

        ## Goals
        - Give Codex a layered review ladder that can inspect repo truth, relation truth, and signal-level quality without skipping prerequisites.
        - Keep L3 blocked unless lower-layer truth is sufficiently green.
        - Reuse existing repo tools (`ns_module_locator_v1.py`, Docker parity tooling, convergence bundle tooling) instead of building parallel engines.
        - Record all 17 governance families in Plane up front to prevent plan drift.

        ## Non-Goals
        - Do not create a new authority extension series.
        - Do not replace GitNexus, Playwright, or OpenMemory with cloned local variants.
        - Do not write canonical shared memory in the first release wave.
        - Do not declare all 12 skills authoritative in v1.1.

        ## Decisions
        - Decision: publish in hybrid form
          - Global reusable skill folders live under `~/.codex/skills`
          - Repo truth, contracts, fixtures, and OpenSpec stay in the main repo
        - Decision: release in waves
          - Wave A foundation
          - Wave B L1
          - Wave C L2
          - Wave D L3
          - Wave E integrated hardening
          - Wave F memory canonicalization
        - Decision: cross-family SPEC unlocks depend on predecessor QA truth
          - downstream family `SPEC-*` cards unlock from `QA-<PREDECESSOR_FAMILY>-IMPL-v1`
          - parent tracking cards are never authoritative unlock sources
        - Decision: intra-wave SPEC chaining is strict
          - only the first family in a promoted wave unlocks from prior-wave truth alone
          - each later family `SPEC-*` also waits for the previous family QA in that same wave
        - Decision: enforce mode contract
          - `blocked_mode`, `advisory_mode`, `authoritative_mode`
        - Decision: enforce common report contract
          - all skill reports share one top-level envelope
        - Decision: split locator work into two gates
          - locator core fix
          - skill wrapper release

        ## Risks / Trade-offs
        - The broadest risk is maintenance overhead across 12 skills. This is mitigated by shared contracts, phased release, and reuse of existing repo tools.
        - The biggest false-positive risk is L3 inventing authority before lower-layer truth is ready. This is mitigated by hard blocked-mode gating.

        ## Release Model
        - `L1`: may become authoritative once release criteria pass.
        - `L2`: advisory first; authoritative only after required L1 truth is green.
        - `L3`: blocked by default in v1.1, with signal-first outputs only after lower-layer truth is green. Multi-Agent Audit does not create evidence.
        """
    ).strip()


def openspec_tasks() -> str:
    return dedent(
        """
        ## 1. Foundation
        - [ ] 1.1 Add the OpenSpec change, shared report contract, and mode contract.
        - [ ] 1.2 Add the skill catalog and skill usage matrix tied to current repo truth docs.
        - [ ] 1.3 Repair and gate locator-core truth separately from the skill wrapper release.

        ## 2. L1 Skills
        - [ ] 2.1 Add Repo Truth Scanner.
        - [ ] 2.2 Add Prompt Reality Checker.
        - [ ] 2.3 Add Docker Truth Auditor.
        - [ ] 2.4 Add Module Reverse Index Fixer after locator core is green.

        ## 3. L2 Skills
        - [ ] 3.1 Add Pipeline Link Verifier.
        - [ ] 3.2 Add TaskMap Consistency Checker.
        - [ ] 3.3 Add Legacy Dependency Detector.
        - [ ] 3.4 Add Prompt Usage Tracer.

        ## 4. L3 Skills
        - [ ] 4.1 Add Narrative Quality Evaluator as evidence-bound signals only.
        - [ ] 4.2 Add Story Pipeline Simulator as stage-level simulation only.
        - [ ] 4.3 Add Context Drift Detector as signal-level drift detection only.
        - [ ] 4.4 Add Multi-Agent Audit as synthesis-only, no-new-evidence skill.

        ## 5. Hardening and Release
        - [ ] 5.1 Validate trigger isolation, common report contract, and real fixture behavior across released skills.
        - [ ] 5.2 Source-import the full 17-family program to Plane before any release promotion.
        - [ ] 5.3 Keep shared memory canonicalization locked until two successful integrated validation rounds.
        """
    ).strip()


def openspec_spec() -> str:
    return dedent(
        """
        ## ADDED Requirements

        ### Requirement: Layered Novel System review skills
        The system SHALL provide a 12-skill review ladder grouped into `L1`, `L2`, and `L3`.

        #### Scenario: Skills are cataloged by layer
        - **WHEN** the main repo skill catalog is generated
        - **THEN** it lists all 12 skills with their layer, purpose, outputs, prerequisites, and delegation boundaries

        ### Requirement: Mode-gated release behavior
        The system SHALL enforce `blocked_mode`, `advisory_mode`, and `authoritative_mode` consistently across the skill ladder.

        #### Scenario: Lower-layer truth is missing
        - **WHEN** a skill lacks its prerequisite truth inputs
        - **THEN** it MUST downgrade to `blocked_mode` rather than infer a verdict

        #### Scenario: L2 only has partial L1 truth
        - **WHEN** an L2 skill runs without all required L1 reports being green
        - **THEN** it MAY run only in `advisory_mode`

        ### Requirement: Common report contract
        Every released skill SHALL emit reports using the shared top-level report envelope.

        #### Scenario: A deterministic skill emits JSON
        - **WHEN** a skill writes its report
        - **THEN** the report includes `schema`, `generated_at_utc`, `repo_root`, `skill_id`, `skill_version`, `target`, `mode`, `status`, `evidence`, `gaps`, `recommendations`, and `blocked_reasons`

        ### Requirement: L3 must remain evidence-bound
        L3 skills SHALL fail closed when relevant lower-layer truth is red and SHALL NOT invent evidence.

        #### Scenario: Multi-Agent Audit runs
        - **WHEN** Multi-Agent Audit receives lower-layer reports
        - **THEN** it synthesizes only those reports and MUST NOT generate new evidence

        ### Requirement: Plane-first phased governance
        The system SHALL source-import the full skill ladder governance program to Plane before promotion waves begin.

        #### Scenario: Plan drift is prevented
        - **WHEN** the skill ladder program is initialized
        - **THEN** all 17 families exist in Plane source form before any family is promoted

        ### Requirement: Cross-family promotion depends on QA truth
        Downstream family `SPEC-*` cards SHALL unlock from predecessor family QA truth, not from parent tracking cards.

        #### Scenario: A later family waits on an earlier family
        - **WHEN** cross-family dependencies are generated
        - **THEN** the authoritative predecessor is `QA-<PREDECESSOR_FAMILY>-IMPL-v1`
        - **AND** parent tracking cards MUST NOT be used as unlock dependencies

        ### Requirement: Intra-wave SPEC chaining is serialized by QA truth
        Within a promoted wave, later family `SPEC-*` cards SHALL wait for the previous family QA truth.

        #### Scenario: Multiple families are promoted in the same wave
        - **WHEN** a wave contains more than one family
        - **THEN** only the first family `SPEC-*` card may unlock from prior-wave prerequisites alone
        - **AND** each later family `SPEC-*` card MUST also depend on the previous family `QA-*` truth
        """
    ).strip()


def skill_markdown(skill: SkillDef) -> str:
    paired = ", ".join(f"`{item}`" for item in skill.paired_generic_skills) or "`none`"
    lines = [
        "---",
        f"name: {skill.skill_id}",
        f"description: {skill.description}",
        "---",
        "",
        f"# {skill.display_name}",
        "",
        "## Overview",
        skill.purpose,
        "",
        f"Layer: `{skill.layer}`  ",
        f"Family gate: `{skill.family_id}`  ",
        f"Primary release wave: `{skill.primary_wave}`",
        "",
        "## When to Use",
        f"- {skill.recommended_trigger}",
        "",
        "## Do Not Use When",
        *[f"- {item}" for item in skill.do_not_use_when],
        "",
        "## Mode Gate",
        f"- {skill.mode_gate}",
        "",
        "## Inputs",
        *[f"- `{item}`" for item in skill.inputs],
        "",
        "## Primary Repo Sources",
        *[f"- `{path}`" for path in skill.primary_repo_sources],
        "",
        "## Outputs",
        *[f"- `{item}`" for item in skill.outputs],
        "",
        "## Preconditions",
        *[f"- {item}" for item in skill.preconditions],
        "",
        "## Paired Generic Skills",
        f"- {paired}",
        "",
        "## Delegation Boundary",
        skill.delegation_boundary,
        "",
        "## Real Novel System Fixtures",
        *[f"- {case}" for case in skill.fixture_cases],
        "",
        "## Status Shape",
        f"- Allowed statuses or status families: {', '.join(f'`{item}`' for item in skill.status_shape)}",
        f"- Use the shared report contract from `{REPORT_CONTRACT_PATH.relative_to(REPO_ROOT).as_posix()}`",
        f"- Use the shared mode contract from `{MODE_CONTRACT_PATH.relative_to(REPO_ROOT).as_posix()}`",
    ]
    return "\n".join(lines)


def openai_yaml(skill: SkillDef) -> str:
    default_prompt = f'Use ${skill.skill_id} to {skill.purpose[0].lower() + skill.purpose[1:]}'
    return "\n".join(
        [
            "interface:",
            f'  display_name: "{skill.display_name}"',
            f'  short_description: "{skill.short_description}"',
            f'  default_prompt: "{default_prompt}"',
            "",
            "policy:",
            "  allow_implicit_invocation: true",
        ]
    )


def write_skill(skill: SkillDef) -> None:
    skill_root = SKILLS_ROOT / skill.skill_id
    write_text(skill_root / "SKILL.md", skill_markdown(skill))
    write_text(skill_root / "agents" / "openai.yaml", openai_yaml(skill))


def main() -> None:
    now = utcnow()
    write_json(REPORT_CONTRACT_PATH, common_report_contract(now))
    write_json(MODE_CONTRACT_PATH, mode_contract(now))
    write_json(SKILL_CATALOG_PATH, catalog_payload(now))
    write_text(USAGE_MATRIX_PATH, usage_matrix_md(now))

    write_text(CHANGE_ROOT / "proposal.md", openspec_proposal(now))
    write_text(CHANGE_ROOT / "design.md", openspec_design(now))
    write_text(CHANGE_ROOT / "tasks.md", openspec_tasks())
    write_text(CHANGE_SPEC_ROOT / "spec.md", openspec_spec())

    for skill in SKILLS:
        write_skill(skill)

    summary = {
        "schema": "novel_system_skill_ladder_generation_summary_v1",
        "generated_at_utc": now,
        "change_id": CHANGE_ID,
        "repo_outputs": [
            str(REPORT_CONTRACT_PATH),
            str(MODE_CONTRACT_PATH),
            str(SKILL_CATALOG_PATH),
            str(USAGE_MATRIX_PATH),
            str(CHANGE_ROOT / "proposal.md"),
            str(CHANGE_ROOT / "design.md"),
            str(CHANGE_ROOT / "tasks.md"),
            str(CHANGE_SPEC_ROOT / "spec.md"),
        ],
        "skill_count": len(SKILLS),
        "skill_ids": [skill.skill_id for skill in SKILLS],
        "mainline_truth_refs": [
            rel(FULL_BLUEPRINT_PATH),
            rel(CAPABILITY_LANDSCAPE_PATH),
            rel(ATLAS_PATH),
            rel(CODE_PROMPT_MAP_PATH),
            rel(TASKMAP_JSON_PATH),
            rel(DOCKER_TRUTH_JSON_PATH),
        ],
    }
    write_json(REPO_ROOT / "docs/ssot/novel_system_skill_ladder_generation_summary_v1.json", summary)


if __name__ == "__main__":
    main()
