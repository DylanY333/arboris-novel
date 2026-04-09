# Prompt Asset Classification v1

## Purpose
Freeze the first machine-readable human-auditable split between runtime prompt assets, reference-only prompt library assets, and governance prompt artifacts.


## Source of Truth
This document is a derived narrative layer. Runtime truth is frozen first in:
- `docs/ssot/novel_system_runtime_prompt_locator_v1.json`
- `docs/ssot/novel_system_runtime_docker_truth_v1.json`

Use this file for human-readable classification, not as the canonical machine-readable prompt inventory.

## 1. Runtime Canonical Prompt Assets
These are prompt files that currently look like actual runtime prompt surfaces for product flows:

- `backend/prompts/concept.md`
- `backend/prompts/screenwriting.md`
- `backend/prompts/writing.md`
- `backend/prompts/evaluation.md`
- `backend/prompts/extraction.md`
- `backend/prompts/outline.md`
- `backend/prompts/character_extraction.md`
- `backend/prompts/world_extraction.md`

Default owner mapping:
- `Composition Engine / PromptEngine`
- `Composition Engine / StoryEngine`
- `Data & Knowledge` for extraction-oriented prompts where appropriate

## 2. Reference-Only Prompt Library Assets
These are not to be treated as canonical runtime assets unless explicitly promoted through the module registry:

- `backend/prompts/220个/*`

This library currently behaves like:
- inspiration pack
- market/style examples
- prompt archive
- external reference material

It must not be assumed to be consumed by runtime simply because it lives under `backend/prompts/`.

## 3. Governance Prompt Artifacts
These are prompt-related, but they are governance/review/build surfaces rather than runtime prompt sources:

- `artifacts/e2e_longform_mission_v5/prompts/all_prompts_used_manifest_v1.json`
- `artifacts/qa/openclaw_prompt_governance_v2/openclaw_prompt_governance_review_packet_v2.json`
- `artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/openclaw_prompt_governance_review_packet_v2_normalized_v1.json`
- `scripts/tools/build_chatgpt_review_packet_v1.py`
- `scripts/tools/build_chatgpt_review_packet_rollout_v1.py`
- `scripts/tools/validate_openclaw_prompt_governance_v2.py`

## 4. Known Unresolved Gaps

### Gap: Engine overlay refs without concrete files
`task_registry/novel_engine_registry_v1.json` points to:
- `prompt_overlays/explosive_investigation_v1.json`
- `prompt_overlays/rules_cognitive_survival_v1.json`
- `prompt_overlays/comic_rule_disruption_v1.json`
- `prompt_overlays/emotional_status_ascent_v1.json`

No concrete overlay files were found in the baseline inventory.

Current classification:
- status: `UNRESOLVED_RUNTIME_REFERENCE`
- not a valid runtime prompt asset until resolved

## 5. Promotion Rule
Any prompt asset may move from `reference-only` to `runtime canonical` only if:
1. it gets an owning module
2. it gets a consuming runtime flow
3. it is added to the module registry / prompt locator
4. its old reference-only role is either retained explicitly or superseded explicitly
