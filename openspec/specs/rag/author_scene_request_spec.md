# Author Scene Request Specification v1 (NS-RAG-016)

## 1. Purpose
- Establish a single-source-of-truth (SSOT) schema for AuthorSceneRequest (ASR) consumed by Orchestrator v3 (NS-RAG-015) and payload_v3 assembly (NS-WF-001), replacing scattered request shapes across backend/frontend/workflow.
- Define field semantics, constraints, defaults, and merge/precedence behavior against orchestrator_context and stored defaults without introducing validator logic or code changes.

## 2. Scope and Compatibility
- Scope: Orchestrator Layer / SSOT Request Model only; spec-level guidance for how ASR is interpreted and written into orchestrator_context and payload_v3.
- Compatibility: Must align with NS-RAG-015 (Orchestrator v3 intent signals), NS-WF-001 (payload_v3 assembly), and NS-SYS-903 governance; no schema/API changes to backend/app/frontend/orchestrator code.

## 3. Canonical AuthorSceneRequest Schema (SSOT)
Field definitions (types are canonical, all strings are UTF-8; tone/intent/world_tags may be multilingual, including Chinese):
- `request_id` (string, optional): Client-supplied idempotency/token for tracing a single ASR; v1 spec does not require orchestrator-generated ids—if echo/generation is needed, it SHALL be covered in a dedicated implementation task.
- `project_id` (string, optional): Project/workspace identifier; when provided, it MUST align with orchestrator-context/project metadata but is not newly required by this spec.
- `novel_id` (string, required): Canonical authoring corpus/novel identifier; non-empty, max 128 chars; used across payload_v3 and orchestrator_context.
- `work_id` (string, optional): Legacy alias of `novel_id`; deprecated but MAY be supplied for compatibility; if both are present, `novel_id` is authoritative.
- `chapter_id` (string, required): Chapter identifier within the novel; non-empty, max 128 chars; binds scene scope to chapter-level context.
- `scene_type` (string, required): Scene category label aligned to Template Library/TOON controlled vocabulary; required for orchestrator intent/template selection per NS-RAG-015.
- `intent` (string, required): Short description of the author’s goal for the scene (e.g., “reveal antagonist motive”); 1–256 chars; free-text allowed but SHOULD map to the controlled outline intent vocabulary when available.
- `tone` (string, optional): Desired surface tone/atmosphere; preferred controlled vocabulary aligned to Template Library/TOON tone tags (e.g., tense, gentle, explosive, sweet-romance); free-text permitted with best-effort mapping; defaults per §4.
- `pacing` (string, optional): Target tempo; allowed values `tight`, `balanced`, `leisurely`; free-text variants MAY be mapped; defaults per §4.
- `stakes` (string, optional): Narrative stakes level; allowed values `low`, `medium`, `high`, or a numeric scale 1–5; free-text description MAY be mapped; defaults per §4.
- `focus_characters` (list of string, optional): Character ids prioritized for retrieval/orchestration; items MUST be unique, non-empty, max 64 chars each; empty list is treated the same as omission.
- `world_tags` (list of string, optional): Worldbook/universe tags or slugs used to constrain retrieval; items MUST be unique, kebab/slug format preferred; empty list is treated the same as omission.

## 4. Defaults, Constraints, and Precedence
- Required fields: `novel_id`, `chapter_id`, `scene_type`, and `intent` MUST be present; absence renders the ASR non-compliant (handling is out of scope for this spec). Scene positioning is expressed via chapter_id plus scene_type and author intent without introducing additional identifiers.
- Defaulting rules (in order of evaluation):
  1) ASR explicit value (highest precedence).
  2) Stored project/novel defaults for the same scene/novel_id (if present in orchestrator_context or metadata storage).
  3) Worldbook/world_tags-driven defaults (e.g., tone or stakes derived from tagged lore entries).
  4) System neutral defaults: `tone=neutral`, `pacing=balanced`, `stakes=medium`, `focus_characters=[]`, `world_tags=[]`.
- Conflict resolution:
  - If ASR provides tone/pacing/stakes that differ from orchestrator_context defaults, ASR SHALL override, and orchestrator_context SHALL record both requested and prior values for traceability.
  - `focus_characters` and `world_tags` merge by union of identifiers, with ASR-provided items taking precedence on ordering; duplicates removed.
  - Free-text tone/pacing/stakes SHALL be mapped to the nearest controlled value when possible; if mapping fails, neutral/balanced/medium defaults apply while preserving the raw text in orchestrator_context.intent_signals.raw.
- Default inheritance:
  - When optional tone/pacing/stakes are omitted, Orchestrator v3 SHALL inherit the most recent orchestrator_context defaults (if any); otherwise apply system neutral defaults above.

## 5. Relationship to orchestrator_context and payload_v3
- Ingestion: ASR fields populate `orchestrator_context.intent_signals` (tone, pacing, stakes, intent), `orchestrator_context.scene_ref` (project_id, novel_id, chapter_id, scene_type, request_id, plus optional work_id alias), and RAG filters (focus_characters, world_tags) before template retrieval/ranking per NS-RAG-015.
- Merge/preference:
  - ASR intent signals override project defaults and template/worldbook hints; if absent, orchestrator_context carries the inherited/defaulted values described in §4.
  - Worldbook/world_tags from ASR constrain retrieval scopes; if none provided, orchestrator_context MAY reuse prior scopes or use world defaults.
- Propagation to payload_v3:
  - Downstream consumers read the canonical identifiers (project_id/novel_id/chapter_id/scene_type) as provided; this spec is governance-only and does not require implementation changes.

## Compatibility & Alias Policy
- Canonical identifiers: `project_id` (optional but canonical), `novel_id`, `chapter_id`, and `scene_type` are the governance-aligned fields for ASR identity; `intent`, `tone`, `pacing`, `stakes`, `focus_characters`, `world_tags` remain the canonical intent signals.
- Legacy alias: `work_id` is a deprecated alias for `novel_id`; if both appear, `novel_id` SHALL be authoritative and echoed; if only `work_id` is supplied, it MAY be interpreted as `novel_id` for governance purposes without creating a new required field.
- Precedence/merge: Canonical fields override aliases when both are provided; aliases do not introduce new required inputs; merge rules for optional lists remain as defined in §4.
- Governance-only: This v1 spec is SSOT governance and does not require immediate code changes; any echoing/generation or validator enforcement SHALL be scoped to follow-on tasks (e.g., 016-Impl) to avoid speculative implementation.

## ADDED Requirements

### Requirement: ASR-Required-Completeness
AuthorSceneRequest MUST include `novel_id`, `chapter_id`, `scene_type`, and `intent`; any request missing these fields is non-compliant and SHALL NOT be assumed to default silently.

#### Scenario:
- **GIVEN** an incoming ASR lacking `novel_id` or the chapter_id/scene_type pair
- **WHEN** Orchestrator v3 validates inputs for intake (spec-level)
- **THEN** the ASR is marked non-compliant for missing required fields, and no defaulting of those fields SHALL be implied by downstream consumers

### Requirement: ASR-Defaulting-Determinism
Optional tone/pacing/stakes/focus_characters/world_tags MUST resolve deterministically using the precedence order in §4, with neutral/balanced/medium defaults when no higher-priority source exists.

#### Scenario:
- **GIVEN** an ASR with `intent` provided but no tone/pacing/stakes
- **WHEN** Orchestrator v3 prepares orchestrator_context.intent_signals
- **THEN** tone defaults to neutral, pacing to balanced, stakes to medium (or inherited orchestrator_context values if present), and empty focus_characters/world_tags are treated as no constraints

### Requirement: ASR-Context-Precedence
When ASR provides tone/pacing/stakes that differ from stored project or orchestrator_context defaults, the ASR values SHALL override and be recorded alongside prior values for traceability in orchestrator_context and payload_v3 selection_reason.

#### Scenario:
- **GIVEN** stored defaults set tone=gentle but the ASR specifies tone=tense
- **WHEN** intent_signals are merged for Orchestrator v3
- **THEN** tone=tense is used for retrieval/rerank, the previous gentle value is retained in orchestrator_context metadata, and payload_v3 selection_reason cites the ASR override

### Requirement: ASR-Focus-WorldTags-Semantics
ASR-provided focus_characters and world_tags MUST act as retrieval/orchestration constraints: limit candidate materials/snippets to those matching the identifiers/tags, with union semantics when prior context exists, without changing downstream schema shapes.

#### Scenario:
- **GIVEN** an ASR listing focus_characters [`char_a`, `char_b`] and world_tags [`shadow-war`]
- **WHEN** Orchestrator v3 fetches RAG hits and templates
- **THEN** retrieval is constrained to characters char_a/char_b and lore tagged shadow-war (merged with any existing scopes), and those constraints are recorded in orchestrator_context.auto_rag_trace and payload_v3.scenario_context metadata

### Requirement: ASR-SSOT-Stability
AuthorSceneRequest SHALL be treated as the sole canonical schema for author-facing scene intent; downstream modules (backend/frontend/workflow/orchestrator) MUST NOT invent alternative shapes or rename fields outside this spec while remaining compatible with NS-RAG-015 and NS-SYS-903.

#### Scenario:
- **GIVEN** a new frontend flow integrates with Orchestrator v3
- **WHEN** it sends an AuthorSceneRequest
- **THEN** it uses the canonical fields defined in this spec, and Orchestrator/StoryEngine MUST accept only this shape (plus allowed optional fields), ensuring payload_v3/orchestrator_context remain consistent without parallel request schemas
