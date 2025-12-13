# Writing Knowledge → Evaluator Signals Spec v1 (NS-EVAL-006)

## 1. Purpose and Scope
- Define how Writing Knowledge Library entries (NS-SYS-906) are mapped into existing evaluator dimensions (NS-EVAL-001) as read-only signals: `hook`, `pacing`, `conflict`, `emotion`, `clarity`.
- Spec-only (v1): establishes mapping rules and governance; no runtime implementation or schema/API changes are required or permitted.
- Evaluator acts purely as a consumer; Writing Knowledge, Templates, and pipelines MUST NOT be mutated or back-propagated by this mapping.

## 2. Eligible Knowledge Types and Mapping Targets
- Eligible inputs: KnowledgeEntry objects defined in NS-SYS-906 with stable fields (`knowledge_id`, `category/type`, `tags`, `guidance`, `rationale`, `severity/priority`, `canonical_scope`).
- Mapping targets are limited to existing evaluator dimensions:
  - `hook`: entries tagged for openings, stakes, curiosity gaps, reader capture.
  - `pacing`: entries tagged for rhythm, beat spacing, breathers, acceleration/deceleration.
  - `conflict`: entries tagged for tension, stakes escalation, antagonist pressure, dilemma.
  - `emotion`: entries tagged for affective arc, emotional valence/intensity, reader empathy.
  - `clarity`: entries tagged for coherence, exposition control, referent clarity, POV stability.
- No new evaluator dimensions, signal types, or schema extensions are introduced by this spec.

## 3. Mapping Rules (Deterministic, Importer-Agnostic)
- A KnowledgeEntry contributes a signal hint to a dimension when its `category/type` or `tags` match the dimension taxonomy above; multiple dimensions may receive hints if explicitly tagged in NS-SYS-906.
- Signal hints are deterministic: given the same set of KnowledgeEntries, the derived hints MUST be stable in ordering (e.g., sorted by `knowledge_id`) and weighting (e.g., severity/priority normalization).
- Mapping relies only on NS-SYS-906 stable fields; it MUST NOT depend on importer-specific representations, file layout, or runtime extraction details.
- Hints may adjust evaluator heuristics or thresholds conceptually but MUST NOT alter evaluator schemas or API contracts.

## 4. Usage Constraints and Phase Gating
- Read-only consumption: Evaluator may read KnowledgeEntries to derive hints; it MUST NOT write back, mutate templates, orchestrator payloads, or StoryEngine pipelines.
- Isolation: Hint derivation MUST NOT introduce side effects, auto-edits, or feedback loops into Knowledge, Template, or Importer flows.
- Phaseing: v1 covers mapping definition only; v2/v3 (future) may define implementation tasks or runtime integration and are explicitly out of scope here.

## ADDED Requirements
### Requirement: WK2Eval-Deterministic-Mapping
The system SHALL map eligible KnowledgeEntries to existing evaluator dimensions (`hook`, `pacing`, `conflict`, `emotion`, `clarity`) using only NS-SYS-906 stable fields (category/type, tags, severity/priority, guidance/rationale), producing deterministic hints with stable ordering and weighting.

#### Scenario: Normal mapping to existing dimensions
- **GIVEN** KnowledgeEntries tagged for hook, pacing, and conflict with defined severity/priority
- **WHEN** evaluator-consumable signals are derived
- **THEN** only the existing dimensions receive hints, and the resulting hint set is deterministic for the same inputs

### Requirement: WK2Eval-Degraded-When-Missing
When no applicable KnowledgeEntries exist for a dimension, the mapping SHALL yield no hints for that dimension and the evaluator SHALL fall back to its baseline behavior without failure or schema changes.

#### Scenario: Missing knowledge triggers baseline fallback
- **GIVEN** no KnowledgeEntries match `emotion` or `clarity`
- **WHEN** evaluator signals are derived
- **THEN** no new hints are emitted for those dimensions and the evaluator proceeds with baseline heuristics without errors

### Requirement: WK2Eval-Non-Interference
The mapping SHALL not alter evaluator schemas/APIs, StoryEngine payload schemas, or pipeline behavior; it only supplies optional read-only hints that may influence heuristics without changing contracts.

#### Scenario: Pipeline remains stable with hints present
- **GIVEN** the evaluator pipeline is running with its existing schema (NS-EVAL-001) and APIs unchanged
- **WHEN** writing knowledge hints are provided to hook/pacing/conflict/emotion/clarity
- **THEN** the pipeline input/output schemas remain identical, and only heuristic weights may be conceptually adjusted

### Requirement: WK2Eval-Spec-Consistency
The mapping SHALL remain consistent with NS-SYS-906 (KnowledgeEntry definitions) and NS-EVAL-001 (evaluator dimensions), introducing no new fields, enums, or signal types, and relying solely on the shared definitions.

#### Scenario: Mapping constrained to existing specs
- **GIVEN** KnowledgeEntry fields from NS-SYS-906 and evaluator dimensions from NS-EVAL-001
- **WHEN** mapping rules are authored
- **THEN** they reference only those existing fields/dimensions and do not add or rename any schema elements

### Requirement: WK2Eval-ReadOnly-Consumption
Evaluator-side usage of Writing Knowledge SHALL be read-only: no mutations to KnowledgeEntries, Templates, Importer outputs, or orchestrator/StoryEngine pipelines are permitted, and no back-propagation or auto-editing is allowed.

#### Scenario: No back-propagation allowed
- **GIVEN** evaluator derives hints from Writing Knowledge
- **WHEN** the hints are consumed during scoring
- **THEN** no writes occur to the knowledge library, template storage, importer artifacts, or any upstream pipeline components
