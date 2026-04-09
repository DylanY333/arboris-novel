# Design: Novel System Skill Ladder v1.1

Generated at: `2026-03-17T13:38:38Z`

## Context
The active product truth is the Novel System main repo. Plane remains governance/evidence only. The review system must therefore be repo-first, Docker-aware, and fail-closed whenever lower-layer truth is missing.

Existing truth anchors:
- `docs/arch/novel_system_full_landscape_blueprint_v1.md`
- `docs/ssot/novel_system_capability_landscape_v1.json`
- `docs/arch/novel_system_architecture_atlas_v1.md`
- `docs/taskmaps/novel_system_expanded_taskmap_v1.json`
- `docs/ssot/novel_system_module_code_prompt_map_v1.json`
- `docs/ssot/novel_system_runtime_docker_truth_v1.json`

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
