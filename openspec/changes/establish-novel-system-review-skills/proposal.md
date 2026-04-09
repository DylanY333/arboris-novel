# Change: establish Novel System review skill ladder

Generated at: `2026-03-17T13:38:38Z`

## Why
Novel System now has a converged main-repo truth layer, but Codex still lacks a stable, layered review skill system that knows when to inspect repo truth, prompt truth, Docker truth, taskmap truth, and higher-order runtime signals.

The risk is not "missing more features." The risk is false confidence:
- L3-style judgment before lower-layer truth is green
- prompt or Docker claims made from docs rather than runtime evidence
- taskmap and module ownership drift reappearing because review capability is not systematized

## What Changes
- Add a 12-skill Novel System review ladder split into `L1`, `L2`, and `L3`
- Add shared mode and report contracts so the skills do not drift into incompatible verdict shapes
- Add a repo-side skill catalog and usage matrix tied to the active main-repo truth docs
- Encode the cross-family dependency rule so downstream `SPEC-*` work unlocks from predecessor QA truth rather than parent tracking cards
- Encode intra-wave SPEC chaining so a promoted wave cannot fan out all of its `SPEC-*` cards at once
- Publish the skills in a hybrid model: global reusable skill folders plus repo-side OpenSpec and SSOT artifacts
- Release the skills in phased waves instead of claiming all 12 are authoritative at once

## Impact
- Affected specs: `skill_ladder`
- Affected code: `scripts/tools/`, `docs/arch/`, `docs/ssot/`, `openspec/changes/`, and global skill folders under `~/.codex/skills`
- Affected governance: Plane receives a full source-imported 17-family program, but promotion remains phased
