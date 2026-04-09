# Novel System vNext Migration Mapping v1

## Purpose
This document freezes the migration rules from legacy Novel System assets into the vNext architecture (`M13` through `M17`). It is canonical Builder-facing migration truth for macA-only execution.

## Scope
- Legacy prompt families
- Legacy worldbook and character artifacts
- Legacy reviewer / board / QA packets
- Legacy Lisa intents and OpenClaw assistant surfaces
- Legacy fullchain artifacts (`v1` through `v4`)

## Migration Principles
1. Migrations are mapping operations, not silent reinterpretations.
2. No legacy artifact may become canonical vNext truth without an explicit mapping receipt.
3. Legacy freeform notes do not enter `M4 StoryEngine` inputs.
4. All migrated artifacts must be bound to macA canonical durable roots before seal.

## Prompt Family Mapping
Legacy prompt assets must map into one of four canonical overlay buckets:
- `base_overlay`
- `engine_overlay`
- `repair_overlay`
- `safety_overlay`

### Required Rules
- Existing intake prompts -> `base_overlay` or `engine_overlay`
- Existing review/repair prompts -> `repair_overlay`
- Existing mimicry / contamination / guard prompts -> `safety_overlay`
- No prompt may remain unbucketed after migration.

## Worldbook / Character Mapping
Legacy worldbook and character artifacts must be augmented with:
- `engine_id`
- `voice_constraints_ref`
- `source_migration_ref`

### Required Rules
- Worldbook artifacts without `engine_id` cannot be consumed by vNext story generation.
- Character artifacts without `voice_constraints_ref` remain legacy-only and may not satisfy vNext voice assertions.

## Reviewer / Board / QA Mapping
Legacy reviewer, board, and QA packets must map into:
- `M16A` engine regression inputs
- `M16B` narrative QA inputs
- `M10` narrative UX truth assertions

### Required Rules
- Legacy quality-only packets do not satisfy `M16A`.
- Legacy board summaries must not override artifact-level truth.
- Any mismatch between board and artifact truth becomes a migration defect.

## Lisa / OpenClaw Intent Mapping
Legacy Lisa intents map as follows:
- `outline` -> `M13/M14/M4`
- `draft` -> `M13/M4`
- `rewrite` -> `M5/M16B`
- `hook_repair` -> `M5/M16B`
- `research` -> `M1/M13`
- `prompt_review` -> `M6/M17`

### Required Rules
- Lisa remains a sidecar assistant, not a truth source.
- Lisa transient suggestions may inform proposals, but never bypass `M6` verdict or `M11` governance.

## Fullchain Artifact Mapping
- `mission_v1/v2/v3/v4` -> legacy audit baselines only
- `mission_v5+` -> vNext candidate outputs
- `ui_human_packet_v4` -> legacy baseline
- `ui_human_packet_v5+` -> vNext canonical UI truth candidate

## Migration Completion Criteria
A migration batch is complete only when:
1. Every migrated asset has a mapping record.
2. Every migrated prompt has an overlay bucket.
3. Every migrated story/world/character artifact has required vNext binding fields.
4. Reviewer/board/QA mappings are traceable into `M16A`, `M16B`, and `M10`.
5. Durable retention is verified on macA canonical roots.
