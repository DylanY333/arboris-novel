# Character Patch Glue Specification v1

## 1. Purpose and Scope
- Define how Character Patch Flow v2 (NS-CHAR-003) propagates character updates (goals, conflicts, relationships) into StoryEngine payload_v3 without touching backend code.
- Establish glue behaviors for payload_v3 fields, merge priority between template_context and character_context, and the entry points StoryEngine must hook (pre-outline, pre-chapter).

## 2. Inputs and Outputs
- **Input:** `character_patch_bundle` from Character Patch Flow v2 containing per-character `id`, `display_name`, `goals`, `conflicts`, `relationships[]`, `patch_version`, `source_refs`, `updated_at`.
- **Output:** Updated `payload_v3` blocks:
  - `character_context`: authoritative per-character state with patch metadata (`patch_version`, `updated_at`, `source_refs`).
  - `scenario_context.characters` and `scenario_context.conflicts`: re-materialized views StoryEngine consumes during generation.
  - `toon_scene_structure.character_slots` and `relationship_edges`: refreshed bindings so TOON nodes point to latest character identities and links.
  - `pattern_feature_context.character_signals` (when conflicts/goals map to pacing or conflict motifs) refreshed from patch data.

## 3. Merge Rules
- `character_context` is the source of truth for persona/goal/conflict/relationship details; `template_context` supplies structural beats/valence and placeholder character slots.
- On conflicts between persona data: prefer `character_context`; retain `template_context` only when character fields are absent in the patch bundle.
- Relationship edges: prefer the latest `patch_version`; symmetric edges MUST be normalized (A→B role mirrored to B→A as needed) before writing to payload_v3.
- Patch application is additive/overlay: merge only the fields present in the patch bundle; preserve untouched fields and keep previous `source_refs` when not re-sent.

## ADDED Requirements

### Requirement: Character-Patch-Payload-Update
StoryEngine Glue MUST update `payload_v3.character_context` whenever Character Patch Flow v2 delivers new goals, conflicts, or relationships, storing `patch_version`, `updated_at`, and `source_refs` per character and ensuring `scenario_context.characters` reflects the same values.

#### Scenario: Patch refreshes character goals before generation
- **WHEN** a `character_patch_bundle` with a higher `patch_version` arrives before StoryEngine starts a scene
- **THEN** Glue SHALL replace the character’s goals/conflicts/relationships in `character_context`, copy them into `scenario_context.characters`, and tag the entry with the new `patch_version` and `source_refs`

### Requirement: Merge-Priority-Character-vs-Template
StoryEngine Glue MUST resolve persona conflicts by preferring `character_context` over `template_context` placeholders while keeping template beats/valence untouched; missing persona fields SHALL fall back to `template_context` defaults.

#### Scenario: Template placeholder overridden by character patch
- **WHEN** `template_context` lists a placeholder rivalry but the latest patch sets a different active conflict
- **THEN** Glue SHALL write the patched conflict into `character_context` and `scenario_context.conflicts`, keep template beats unchanged, and avoid reintroducing the placeholder during payload_v3 assembly

### Requirement: Relationship-Edge-Synchronization
StoryEngine Glue MUST translate patched relationships into `toon_scene_structure.relationship_edges` and `scenario_context.conflicts` so each edge is mirrored (A↔B) with consistent role labels and updated `source_refs`.

#### Scenario: New alliance propagates to TOON edges
- **WHEN** a patch adds an alliance between two characters
- **THEN** Glue SHALL create or update the relationship edge in `toon_scene_structure`, mirror the link for both characters, and ensure `scenario_context.conflicts` reflects the alliance state with the same `source_refs`

### Requirement: Entry-Points-Pre-Outline-and-Pre-Chapter
StoryEngine Glue MUST run the patch merge at two entry points: `pre-outline` (before outline/scene planning) and `pre-chapter` (before chapter/scene generation), skipping generation if `patch_version` is newer than the cached payload until the merge completes.

#### Scenario: Patch arrives mid-run before chapter generation
- **WHEN** a new patch version is detected while progressing from outline to chapter
- **THEN** Glue SHALL rehydrate payload_v3 with the latest character context at `pre-chapter`, invalidate stale cached persona data, and only then allow StoryEngine to generate the chapter

### Requirement: Conflict-Goal-Signal-Propagation
StoryEngine Glue MUST map updated goals/conflicts into `pattern_feature_context.character_signals` (e.g., conflict motifs, stakes, escalation checkpoints) so downstream evaluators and template alignment use the refreshed signals.

#### Scenario: Escalated conflict updates pattern features
- **WHEN** a character patch escalates a conflict and adds a new stake
- **THEN** Glue SHALL update `pattern_feature_context.character_signals` with the new conflict motif/stake, keeping links to the character id and `source_refs` so evaluators and template alignment consume the latest stakes
