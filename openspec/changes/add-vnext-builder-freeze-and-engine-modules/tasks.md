## 1. Freeze Sources
- [ ] 1.1 Create the vNext Builder freeze OpenSpec change under `openspec/changes/add-vnext-builder-freeze-and-engine-modules/`.
- [ ] 1.2 Add `proposal.md`, `tasks.md`, and `design.md` with Builder-consumable requirements and contracts.
- [ ] 1.3 Add spec deltas for `novel-system-vnext` and `openclaw-prompt-governance`.
- [ ] 1.4 Add canonical architecture and test matrix documents under `docs/arch/` and `docs/qa/`.
- [ ] 1.5 Add `docs/global_progress_ssot_v2_0.md` to formally supersede `global_progress_ssot_v1_1.md`.

## 2. Novel System Contracts
- [ ] 2.1 Freeze `Module 1-12` as the canonical backbone.
- [ ] 2.2 Freeze `Module 13-17` as the formal extension layer.
- [ ] 2.3 Define `M4` red-line rules so StoryEngine only consumes approved assets.
- [ ] 2.4 Define `M13` engine pack schema with versioning, compatibility, and promotion provenance.
- [ ] 2.5 Define `M14` proposal-only writeback contract.
- [ ] 2.6 Define `M15` voice registry and decision-pattern constraints.
- [ ] 2.7 Split `M16` into `M16A` and `M16B`.
- [ ] 2.8 Define `M17` ingestion states and license/mimicry guard.

## 3. OpenClaw / Lisa Contracts
- [ ] 3.1 Freeze Lisa as a six-intent assistant: `research`, `outline`, `draft`, `rewrite`, `hook_repair`, `prompt_review`.
- [ ] 3.2 Define `snapshot_only` and `execute_guarded` as Novel System UX aliases, not OpenClaw native mode names.
- [ ] 3.3 Add zero-token provider adapter contract with health/auth/schema/audit/fallback fields.
- [ ] 3.4 Require visible `risk_flags`, `mutation_plan_ref`, `evidence_ref`, `rollbackability`, and `safety_mode`.

## 4. Migration and Governance
- [ ] 4.1 Freeze migration rules for legacy prompt families into `base`, `engine`, `repair`, and `safety` overlays.
- [ ] 4.2 Freeze migration rules for legacy worldbook / character assets into engine-aware and voice-aware forms.
- [ ] 4.3 Freeze migration rules for legacy reviewer / board / QA artifacts into `M16A`, `M16B`, and `M10`.
- [ ] 4.4 Freeze migration rules for legacy Lisa intents into `M13`, `M14`, and `M17`.
- [ ] 4.5 Freeze macA-only host lock, repo/worktree lock, git lock, and durable-output lock.

## 5. Test Matrix
- [ ] 5.1 Define artifact truth, engine truth, content quality, UI flow, Lisa, lock, and release test cases.
- [ ] 5.2 Define cross-surface ID assertions for dashboard, WritingDesk, Lisa, API, DB, and board.
- [ ] 5.3 Define zero-token adapter fallback tests and safety gates.
