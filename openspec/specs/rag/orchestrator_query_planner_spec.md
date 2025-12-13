# Orchestrator Query Planner Specification v1 (NS-RAG-017)

## 1. Purpose
- Define a deterministic, explainable Query Planner that converts a canonical AuthorSceneRequest (NS-RAG-016, ASR) into a multi-source query plan for Orchestrator v3 (NS-RAG-015) without changing runtime orchestrator code.
- Decouple planning from execution: the planner only decides profiles, sources, budgets, priority, and fallback rules; downstream engines execute and rank.
- Provide a governance-friendly QueryPlan structure that is serializable for audit and regression tests and aligns with Template Layer Glue (NS-RAG-046 family) semantics.

## 2. Scope & Boundaries
- Inputs: ASR fields (intent, tone, pacing, stakes, focus_characters, world_tags, request/scene/work identifiers) and scene_type when present from ASR or outline bindings; optional orchestrator runtime knobs already allowed by NS-RAG-015 (e.g., global_budget caps, enabled_sources flags).
- Outputs: QueryPlan (spec contract only) containing profile, ordered steps per source (Template/Pattern/RAG/Worldbook/History/Character), budgets, planning weights, priorities, fallbacks, and rationale strings.
- The planner MUST NOT execute retrieval, modify orchestrator scoring/ranking (delegated to Template Ranking NS-RAG-046), introduce new hidden heuristics, or depend on code-only helpers; it only emits deterministic instructions and explanations derived from ASR and declared knobs.
- The planner MUST NOT mutate ASR, templates, or worldbook entities; it only consumes canonical ASR fields (NS-RAG-016) and emits a plan that Orchestrator v3 consumes read-only (NS-RAG-015).
- The planner MUST respect Template Layer Glue rules for tag/CE alignment and MUST NOT redefine Template Ranking logic (NS-RAG-046) or Decision layer content selection.

## 3. Interface & Responsibilities
- Responsibilities:
  - Read ASR and optional runtime caps; select a QueryProfile deterministically using scene_type (if present), intent, tone/pacing/stakes signals.
  - Emit ordered source steps with budgets, planning weights, priority, and fallback paths; attach rationale templates referencing ASR fields.
  - Enforce global and per-source invariants (stable ordering, deterministic widening paths, no implicit execution); expose the QueryPlan for orchestrator_context/payload_v3 consumption without requiring runtime state beyond ASR plus declared source availability.
- Non-responsibilities:
  - No execution of queries, ranking, or scoring beyond priority numbering.
  - No mutation of ASR or downstream engines; no schema changes to Template Library, RAG, Worldbook, or Character stores; no dependence on Orchestrator v3 runtime cache/state outside ASR and explicit knobs.
  - No stochastic decisions; same inputs → identical QueryPlan (including rationale strings).

## 4. Query Profile Mapping
- Deterministic mapping from ASR signals to profiles (fallback to `default` if unknown/missing):

| Profile | Triggers (scene_type/intent) | Source Order | Per-Source Budget (example defaults) | Fallback |
| --- | --- | --- | --- | --- |
| default | missing/unknown scene_type or neutral intents | Template → RAG → Character → Worldbook | Template: top_k=3, max_tokens=1200; RAG: top_k=4, max_tokens=1000; Character: max_items=2; Worldbook: max_items=2 | If Template empty → RAG widen tags; if RAG empty → expand intent-derived keywords; if Character/Worldbook empty → no-op |
| high_conflict | scene_type ∈ {conflict, confrontation} or intent contains escalate/oppose or stakes=high | Template → RAG → Character → Worldbook | Template: top_k=5; RAG: top_k=6; Character: max_items=3; Worldbook: max_items=3 | Template miss → widen conflict tags then RAG; RAG miss → relax relation filters; Character miss → continue to Worldbook |
| romance | intent romance/reconcile; tone soft/warm; pacing=leisurely | Template → Character → RAG → Worldbook | Template: top_k=4; Character: max_items=3; RAG: top_k=3; Worldbook: max_items=2 | Template miss → RAG with softened filters; Character miss → RAG before Worldbook |
| mystery | intent investigate/reveal/clue; tone tense/quiet; pacing=tight | RAG → Template → Worldbook → Character | RAG: top_k=6; Template: top_k=3; Worldbook: max_items=3; Character: max_items=2 | RAG miss → relax keyword filters then Template; Template miss → Worldbook clue expansion |
| worldbuilding | scene_type world/lore/exposition or world_scope/world_tags emphasized | Worldbook → Template → RAG → Character | Worldbook: max_items=4; Template: top_k=3; RAG: top_k=3; Character: max_items=1 | Worldbook miss → expand world_scope/tags; Template miss → RAG broad scope |

- Profiles MUST use snake_case identifiers and remain stable; default applies when no trigger matches.

## 5. Multi-Source Strategy
- Allowed sources (no speculative additions): `template`, `pattern`, `rag` (generic document/snippet retrieval), `worldbook`, `history`, `character`. Each source entry declares its retrieval target and may hold multiple queries per source.
- Template: use ASR.scene_type (if provided) and intent-derived tags plus tone/pacing/stakes; apply Template Layer Glue constraints (CE/tag alignment, no schema changes). Profiles decide whether Template is first or after RAG/Pattern.
- Pattern: retrieve mined scene patterns (NS-RAG-015) matching ASR intent signals, stakes, and focus_characters; pattern steps may precede or accompany Template steps to seed structured retrieval without executing template ranking.
- RAG: construct queries from ASR intent text (keywordized), scene_type (if present), tone/pacing/stakes, focus_characters, world_tags, and constraints; fallback widening = relax tag filters or increase top_k as defined per profile.
- History: retrieve prior scenes/chapters from orchestrator_context/payload_v3 histories to preserve continuity; scoped by chapter_id, outline_node_id, or focus_characters when present.
- Worldbook: query entities/relations when world_tags/world_scope/locations/factions provided; restrict scope to ASR.world_scope or inherited world tags when present; history-derived scopes do not mutate worldbook.
- Character: retrieve sheets/arcs/relationships for ASR.focus_characters; when present, Character retrieval precedes Worldbook relation expansion unless profile overrides (only mystery profile places Character last).
- Cross-source fusion: QueryPlan only sets ordering/preference (Template and Pattern results precede RAG for same priority tier); actual merge is downstream, but planner defines precedence notes in rationale.

## 6. Budget, Priority, and Fallback Model
- Global budget: `global_budget` carries caps (max_tokens, max_items, time_cap_ms, max_queries/max_results) honored across steps; per-source budgets MAY be tighter but not exceed global caps or total top_k equivalents.
- Per-source budget fields: `{top_k?, max_items?, max_tokens?, time_cap_ms?, planning_weight?}` with deterministic defaults per profile; omitted fields inherit global caps. `planning_weight` is a planner-only emphasis signal (not a ranking weight) used to bias budget allocation between sources.
- Priority: lower integer = earlier execution; ties resolved by the explicit source order listed in the profile; planner MUST specify deterministic ordering for multiple queries within the same source.
- Fallback: each step defines `fallback` actions (widen tags/keywords, move to next source, or mark degraded); planner MUST specify deterministic widening rules and stop conditions when budgets exhausted. When required ASR fields are missing, the planner follows a fail-soft policy: emit a minimal deterministic plan (Template + Pattern with default budgets) rather than failing open, and never invents new query categories beyond the allowed list.

## 7. QueryPlan Output Structure (Spec Contract)
```yaml
QueryPlan:
  planner_version: string          # e.g., "ns-rag-017.v1"
  profile: string                  # one of the defined profiles; "default" if none matched
  global_budget:
    max_tokens?: int
    max_items?: int
    max_queries?: int              # total planned query count cap
    time_cap_ms?: int
  steps:
    - source: "template" | "pattern" | "rag" | "worldbook" | "history" | "character"
      planning_weight?: number     # planner-only emphasis, not used for ranking
      queries?:                    # optional multi-query list for the same source
        - scene_type?: string
          intent?: string
          tags?: string[]
          focus_characters?: string[]
          world_scope?: string
          world_tags?: string[]
          stakes?: string
          keywords?: string[]
      query:                       # source-specific payload derived from ASR
        scene_type?: string
        intent?: string
        tags?: string[]            # CE/Template-aligned tags or ASR keywords
        focus_characters?: string[]
        world_scope?: string
        world_tags?: string[]
        stakes?: string
        keywords?: string[]        # derived from ASR.intent or provided constraints
      budget:
        top_k?: int
        max_items?: int
        max_tokens?: int
        time_cap_ms?: int
      priority: int
      fallback:
        widen: string[]            # deterministic directives (e.g., ["relax_conflict_tags"])
        next_step: string          # source id to fall through to
        on_empty: string           # description of deterministic outcome (e.g., "mark_degraded")
      rationale: string            # rule-based, non-LLM template citing ASR fields and profile
  invariants:
    - stable_ordering              # steps sorted by priority then profile order
    - deterministic_rationales     # rationale generated from templates, not free text
    - no_hidden_sources            # only declared sources appear
    - consume_only_integration     # planner output is read-only for downstream orchestrator steps
```
- Fields are snake_case; required: `planner_version`, `profile`, `steps[]`, each step’s `source`, `budget`, `priority`, `fallback`, `rationale`. Optional: `global_budget` fields, `query`/`queries` keys as applicable.
- Orchestrator v3 (NS-RAG-015) consumes the QueryPlan as read-only input for execution/ranking; the planner may read orchestrator_context histories or available source flags when constructing History steps but does not mutate orchestrator_context/payload_v3 beyond attaching the emitted plan metadata for traceability.

## 8. Explainability & Determinism
- Same ASR + same runtime knobs MUST yield identical QueryPlan (profile selection, budgets, ordering, rationale).
- Rationale strings use deterministic templates such as: `"profile=high_conflict because scene_type=conflict intent=escalate → sources [template, rag, character, worldbook]"`.
- No stochastic sampling or hidden feature flags; all decisions trace back to this spec’s tables/rules.

## ADDED Requirements
### Requirement: Planner-Boundary-Compliance
The Query Planner MUST read ASR + allowed orchestrator knobs, select a QueryProfile, and emit a QueryPlan with ordered steps, budgets, priorities, fallbacks, and rationales; it MUST NOT execute queries, alter orchestrator scoring, or rely on hidden heuristics beyond the rules defined here.

#### Scenario: Planning without execution
- **WHEN** an ASR arrives with `scene_type=conflict`, `intent=escalate`, `focus_characters=[A,B]`
- **THEN** the planner SHALL select the appropriate profile, output ordered steps with budgets and rationale, and stop after emitting the QueryPlan without performing any retrieval or rerank

### Requirement: Profile-Mapping-Determinism
The planner MUST map ASR.scene_type/intent/tone/pacing/stakes/focus_characters/world_tags to a deterministic profile from the mapping table, defaulting to `default` when signals are missing or unmapped, and must include sources implied by those canonical fields.

#### Scenario: Unknown scene type uses default but preserves ASR-driven sources
- **GIVEN** ASR has `scene_type` missing, `intent=reflect`, `focus_characters=[hero]`, and `world_tags=[ruins]`
- **WHEN** the planner builds a plan
- **THEN** it SHALL pick profile=`default`, apply the default budgets, and order sources as Template → Pattern → RAG → Character → Worldbook with rationale citing the missing scene_type while still scheduling Character and Worldbook because the ASR provided focus_characters and world_tags

### Requirement: Multi-Source-Plan-Shape
The planner MUST emit a QueryPlan containing multiple source steps (template, pattern, worldbook, history, character as applicable) with per-source budgets, planning weights, and optional multiple queries per source, all within the global budget.

#### Scenario: Plan includes multi-source, multi-query steps
- **GIVEN** ASR includes `intent=investigate`, `outline_node_id=abc`, `focus_characters=[detective]`, and `world_tags=[city-night]`
- **WHEN** the planner constructs the QueryPlan
- **THEN** it SHALL emit steps for Template, Pattern, History (scoped by outline_node_id), Character, and Worldbook, with at least one source containing multiple queries (e.g., Pattern queries for beats and motifs) and each step declaring budgets/planning_weight and priority consistent with the selected profile

### Requirement: High-Conflict-Prioritization
For high_conflict triggers, the planner MUST choose `high_conflict` profile, allocate the defined higher Template/RAG budgets, respect global budget caps, and order sources Template → RAG → Character → Worldbook with conflict-aware widening steps.

#### Scenario: Conflict intent escalates budgets within global caps
- **GIVEN** ASR.scene_type=`conflict`, intent=`escalate`, and a `global_budget.max_queries=8`
- **WHEN** the planner constructs the QueryPlan
- **THEN** it MUST use profile=`high_conflict`, set Template top_k ≥5 and RAG top_k ≥6 but trim to honor the global max_queries, keep priority ordering Template(1) → RAG(2) → Character(3) → Worldbook(4), and set fallbacks: Template miss → widen conflict tags then RAG; RAG miss → relax relation filters before proceeding

### Requirement: Character-Before-Worldbook
When ASR.focus_characters is present (non-empty), the planner MUST schedule a Character retrieval step ahead of Worldbook relation expansion, unless the selected profile explicitly lists Worldbook earlier (only `mystery` profile).

#### Scenario: Character precedes worldbook
- **GIVEN** ASR includes `focus_characters=[protagonist]` and profile=`high_conflict`
- **WHEN** the plan is built
- **THEN** Character retrieval SHALL appear before Worldbook, with rationale citing focus_characters, and Worldbook expansion SHALL occur afterward using Character outputs if available

### Requirement: Fail-Soft-Minimal-Plan
When required ASR identity fields are missing (scene_type or chapter_id) or optional signals are empty, the planner MUST still emit a deterministic minimal plan limited to Template and Pattern steps with default budgets and explicit rationale indicating degradation, without inventing new sources.

#### Scenario: Missing scene_type yields minimal plan
- **GIVEN** ASR omits `scene_type` and `chapter_id` but contains `intent=recap`
- **WHEN** the planner builds a plan
- **THEN** it SHALL emit a minimal plan with Template and Pattern steps only, each with default budgets and explicit degraded rationale, and SHALL not add History/Worldbook/Character steps because the needed ASR fields are absent

### Requirement: Template-Fallback-Widening
If a Template step returns empty, the planner MUST specify deterministic fallback widening per profile (e.g., relax template tags or shift to RAG) rather than aborting or relying on implicit heuristics.

#### Scenario: Template empty triggers RAG fallback
- **GIVEN** ASR.profile=`romance` and the Template step is empty
- **WHEN** evaluating fallback
- **THEN** the planner SHALL instruct to widen template tags (soften tone filters) and, if still empty, proceed to RAG with the romance budgets and record rationale indicating the widening path

### Requirement: Zero-Hidden-Heuristics
All planner decisions (profile selection, source order, budgets, fallbacks) MUST be explainable via this spec’s rules and tables; rationale strings SHALL reference ASR fields and profile rules, not opaque code paths.

#### Scenario: Audit reveals no hidden helpers
- **GIVEN** a QueryPlan is inspected for governance
- **WHEN** validators compare profile selection, budgets, and fallbacks against this spec
- **THEN** every decision SHALL be traceable to the defined mapping table or fallback rules, with rationale strings showing which ASR fields drove each choice
