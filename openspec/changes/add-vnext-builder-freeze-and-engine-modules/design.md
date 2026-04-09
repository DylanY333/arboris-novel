## Context
- Novel System currently has a stable `Module 1-12` backbone but lacks a formal engine-aware layer for novel core engines, engine experiments, voice registries, regression benches, and narrative safety.
- Prior work proved longform quality issues were caused by raw analysis text leaking into canonical generation and by missing engine-specific evaluation.
- macA is the only canonical product mutation target. macB is governance-only.

## Goals
- Freeze a Builder-consumable architecture that extends the current system without forking it.
- Make engine packs, engine experiments, voice constraints, and narrative safety first-class artifacts.
- Make Lisa/OpenClaw integration explicit, Chinese-first, and governed.
- Make zero-token routing an adapter contract with deterministic fallback.
- Formalize macA-only fail-closed authority for product mutation and final seal.

## Non-Goals
- No implementation of the engine modules in this change.
- No cutover/release promotion.
- No replacement of existing backbone modules with a new parallel framework.

## Decisions
### 1. Canonical Module Strategy
- `Module 1-12` remain the backbone.
- `Module 13-17` are added as extensions and must integrate into the backbone rather than duplicating it.

### 2. Engine Registry as Artifact Layer
- `M13` stores executable engine packs, not tags.
- Each engine pack must carry required artifacts, pressure rules, hook types, version, compatibility, and promotion provenance.

### 3. Engine Lab is Proposal-Only
- `M14` can generate experiment artifacts and candidate deltas.
- `M14` cannot directly mutate canonical prompts, worldbook, characters, or story outputs.
- Canonical promotion chain is:
  - `M14 -> M6 verdict -> M5/M16 acceptance -> M11 governed writeback`

### 4. Voice is More Than Dialogue
- `M15` must capture both expression and action-shaping behavior.
- `forbidden_decision_patterns` is required to prevent character drift that cannot be detected from dialogue alone.

### 5. Dual Evaluation Lanes
- `M16A` validates engine activation and engine-specific regression.
- `M16B` validates reader-facing narrative quality and UX coherence.
- A story run is not acceptable unless both lanes pass.

### 6. Narrative Safety is a State Machine
- `M17` tracks references through explicit ingestion states from raw input to canonical-safe form.
- Anything not at `canonical_safe` is forbidden from entering final story generation.

### 7. StoryEngine Consumption Boundary
- `M4` only consumes approved engine packs, overlays, worldbook, characters, routes, and obligation artifacts.
- Raw notes, scratchpads, transient Lisa comments, reviewer freeform notes, and external raw source text are forbidden inputs.

### 8. Zero-Token as Adapter, Not Truth Source
- `openclaw-zero-token` is treated as a provider adapter for selected high-value model steps.
- It must expose auth, browser session, schema compliance, security audit, and fallback receipts.
- On failure, it must automatically route to the existing configured provider layer without bypassing evaluation or governance.

### 9. macA-Only Authority
- Product mutation and final review output retention only occur on macA canonical repo or allowed macA worktrees.
- `ENGINE_AUTHORITY_SENTINEL` and `NARRATIVE_AUTHORITY_SENTINEL` must both pass for engine or narrative mutations.

## Risks / Trade-offs
- Without a migration layer, Builder will create ad-hoc adapters. This is mitigated by freezing `SPEC-NS-MIGRATION-001`.
- Zero-token increases provider complexity. This is mitigated by explicit adapter contracts and fallback receipts.
- Multiple evaluation lanes increase work, but they prevent false-positive "quality pass" states.

## Migration Plan
1. Freeze architecture and migration contracts.
2. Map legacy prompt families to base/engine/repair/safety overlays.
3. Map legacy worldbook and character artifacts to engine-aware and voice-aware forms.
4. Map legacy reviewer/board/QA artifacts to `M16A`, `M16B`, and `M10` narrative UX assertions.
5. Map legacy Lisa intents to the new six-intent matrix and safety aliases.

## Open Questions
- Which existing dashboard surfaces should be promoted first to satisfy the five-entry canonical journey?
- Which legacy longform assets need re-generation to adopt engine-aware IDs and voice registry versions?
