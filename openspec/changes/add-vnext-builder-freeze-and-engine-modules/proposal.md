# Change: vNext Builder Freeze and Engine Modules

## Why
- The current Novel System architecture is missing a formal engine-aware layer for longform generation, prompt governance, voice control, and narrative safety.
- The current global progress SSOT still states "No new modules", which conflicts with the approved vNext direction and blocks Builder execution from a stable canonical source.
- Product mutation must be anchored to the macA canonical repo, with OpenClaw Lisa and zero-token routing defined as governed adapters rather than parallel truth sources.

## What Changes
- Freeze `Module 1-12` as the canonical backbone and add `Module 13-17` as the formal vNext extension layer.
- Introduce an engine pack schema, engine lab proposal-only contract, voice registry expansion, dual evaluation lanes, and narrative safety ingestion states.
- Define `openclaw-zero-token` as a provider adapter with strict fallback to existing configured model providers.
- Supersede the old global progress SSOT with a new v2.0 freeze document.
- Define macA-only host, repo, git, and durable output locks as Builder-critical contracts.

## Impact
- Affected specs:
  - `novel-system-vnext`
  - `openclaw-prompt-governance`
- Affected code/systems:
  - Dashboard / WritingDesk entry surfaces
  - StoryEngine input contract
  - PromptEngine / Lisa governance
  - Runtime validation / QA / seal gates
  - Host lock and durable output retention
