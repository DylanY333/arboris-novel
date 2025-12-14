# Revision Scope Governance Specification v1 (NS-WF-005-B)

## Overview / Purpose
- Establish Revision Scope as a governance-only boundary that frames how scene revisions are evaluated without behaving as a generation engine.
- Clarify the limits of what a revision review MAY read (Scenario History, evaluator_context, orchestrator_context metadata) and which conditions can describe a regeneration request.
- Prevent scope creep that could corrupt payload_v3 semantics by freezing revision interactions to reference-only behaviors aligned with Scenario History SSOT (NS-WF-005-A).

## Preconditions
- Scenario History SSOT (NS-WF-005-A) MUST be available and populated for the chapter/scene under review; Revision Scope may not synthesize history or rely on alternate carriers.
- Each revision attempt references a specific Scenario History entry so canonical identifiers (`project_id`, `novel_id`, `chapter_id`, `scene_type`, `request_id`) and payload_v3 snapshot pointers stay intact.
- Revision governance relies on the same evaluator_context and orchestrator_context semantics already defined in StoryEngine glue and evaluator specs; no additional schemas are introduced here.

## Allowed Operations
- Read-only traversal of Scenario History entries to inspect the referenced `payload_v3`, `orchestrator_context.decision_trace`, and fixed evaluator_context scene_scores.
- Compare evaluator_context.scene_scores or orchestrator_context warnings across adjacent Scenario History entries to determine if degradation or policy violation warrants a regeneration request.
- Describe qualitative conditions for regeneration such as: recorded evaluator_context scores falling below pre-agreed thresholds, `payload_v3.orchestrator_context.warnings[]` citing stale material, or conflicting `scene_type` lineage within Scenario History; these descriptions remain advisory and do not mutate upstream data.
- Pass read-only references (identifiers, trace pointers) forward to other governance modules so they can build their own evidence packs without Revision Scope reformatting or caching data.

## Forbidden Operations
- Directly writing, patching, or forking `payload_v3` snapshots; Revision Scope SHALL NOT modify any payload block, list ordering, or slot name.
- Mutating or creating any SSOT entries, including Scenario History, orchestrator_context, evaluator_context, template_context, or prompt metadata.
- Introducing implicit or silent fallback behaviors (e.g., auto-generating missing evaluator_context fields, inventing warnings) when SSOT data is absent.
- Adding new decision paths, carriers, or slots beyond what referenced SSOTs already declare; all governance logic stays descriptive.
- Calling StoryEngine, Orchestrator, Evaluator, or Prompt Orchestrator directly; Revision Scope can only request regeneration via higher-level governance workflows and may not orchestrate runs itself.

## Relationship Boundaries
- **Evaluator (NS-EVAL-001):** Revision Scope may reference `payload_v3.evaluator_context` to cite hook/pacing/conflict/emotion/clarity outcomes and suggested_edits, but it exerts no control over evaluator pipeline execution or scoring thresholds.
- **Prompt Orchestrator / PromptEngine prompt orchestration (NS-PE-010 / backend/app/services/story_engine/prompt_orchestrator.py):** Revision Scope may reference emitted prompt lineage (e.g., block ordering, decision_trace references) solely to explain prior attempts; it cannot override prompt construction, inject new branches, or request alternative prompt families.

## Out of Scope
- Implementing revision engines, editors, or StoryEngine changes.
- Any backend, UI, database, cache, or persistence strategies for storing revisions or Scenario History expansions.
- Merge semantics, payload diff tooling, or SSOT mutation policies.
- Direct integrations with WritingDesk, Evaluator execution control, or PromptEngine runtime overrides.

## Requirements

### Requirement: RevisionScope-Governance-Boundary
Revision Scope MUST operate purely as a governance boundary that references Scenario History SSOT entries and existing payload_v3 snapshots without invoking generation or altering upstream data flows.

#### Scenario: Governance request references Scenario History
- **GIVEN** a revision review cites a Scenario History entry with canonical identifiers and a payload_v3 pointer
- **WHEN** Revision Scope evaluates whether the scene should be revisited
- **THEN** it SHALL treat the entry as read-only evidence, avoid creating alternate histories, and limit its output to governance guidance (e.g., “regen recommended”) rather than new payload content

### Requirement: RevisionScope-ScenarioHistory-Dependency
Revision Scope SHALL require a Scenario History SSOT entry before issuing observations or recommendations so lineage remains traceable and consistent with NS-WF-005-A.

#### Scenario: Missing Scenario History blocks action
- **GIVEN** a revision request lacks a Scenario History entry for the targeted `chapter_id` and `scene_type`
- **WHEN** Revision Scope attempts to analyze the case
- **THEN** it MUST stop and request that Scenario History be populated first (via NS-WF-005-A processes) instead of inventing surrogate payload references

### Requirement: RevisionScope-Regeneration-Conditions
Regeneration MAY be requested only when descriptive conditions grounded in existing SSOT data are met, such as degraded evaluator_context scores, explicit `payload_v3.orchestrator_context.warnings[]`, or conflicting Scenario History lineage; Revision Scope SHALL document these reasons without altering the SSOTs.

#### Scenario: Degraded scores justify regen request
- **GIVEN** Scenario History shows that the latest payload_v3 snapshot carried `evaluator_context.scene_scores.hook_strength` and `conflict_intensity` far below prior entries while `payload_v3.orchestrator_context.warnings[]` cite stale references
- **WHEN** Revision Scope reviews the entry
- **THEN** it MAY mark the scene for regeneration, citing those existing SSOT fields verbatim, and SHALL refrain from editing the payload or warnings in the process

### Requirement: RevisionScope-No-Payload-Mutation
Revision Scope MUST NOT mutate payload_v3, orchestrator_context, evaluator_context, Scenario History, or any other SSOT; attempts to fork, rewrite, or merge these structures are explicitly forbidden.

#### Scenario: Attempted payload edit is blocked
- **GIVEN** a reviewer proposes to “hot-fix” `payload_v3.template_context` inside Revision Scope
- **WHEN** the governance layer receives this request
- **THEN** it SHALL reject the edit, record that SSOT mutations are prohibited, and direct the reviewer to submit a separate Architect-level spec if schema changes are desired

### Requirement: RevisionScope-No-Implicit-Fallbacks
Revision Scope SHALL NOT fabricate evaluator_context data, prompt traces, or warnings when SSOT inputs are missing; absence MUST be reported as a governance gap instead of filled with synthetic content.

#### Scenario: Missing evaluator_context is surfaced, not synthesized
- **GIVEN** Scenario History points to a payload_v3 snapshot whose `evaluator_context` is empty
- **WHEN** Revision Scope compiles its recommendation
- **THEN** it SHALL state that evaluator data is unavailable and refuse to invent placeholder scores or implied approvals, instructing upstream owners to re-run the Evaluator if needed

### Requirement: RevisionScope-Reference-Only-Integrations
Revision Scope SHALL treat Evaluator outputs and Prompt Orchestrator lineage as reference-only inputs: it may quote `payload_v3.evaluator_context` findings or PromptEngine prompt orchestration traces, but it SHALL NOT instruct Evaluator reruns or override prompt sequencing.

#### Scenario: Prompt lineage cited without override
- **GIVEN** a Scenario History entry links to `orchestrator_context.decision_trace` and PromptEngine prompt orchestration blocks used in the prior attempt
- **WHEN** Revision Scope explains why a regen is requested
- **THEN** it MAY cite the decision_trace and prompt lineage as references while explicitly avoiding any directive that would re-sequence Prompt Orchestrator behavior or alter Evaluator scoring
