# Change: Refactor Novel System Module Boundaries and Navigation

## Why
- The canonical macA repo contains usable domain code, but the system is navigated through multiple competing classification systems: runtime code paths, runner-era module maps, prompt/reference libraries, and governance/release artifacts.
- Engineers cannot reliably answer three basic questions without grep-heavy archaeology:
  - where a module actually lives
  - which prompts a module truly consumes
  - which UI/API/contracts belong to the same bounded context
- GitNexus is not yet available as a live architecture index. Current state is `repos: []` in MCP, no `gitnexus` binary on macA, and no indexed canonical repo.

## What Changes
- Freeze five bounded contexts as the architecture navigation backbone:
  - `Data & Knowledge`
  - `Composition Engine`
  - `Author Experience`
  - `Governance & Release Truth`
  - `Platform & Runtime`
- Introduce a canonical module registry draft that maps module ids to runtime paths, prompt assets, contracts, UI surfaces, tests, owners, and dependencies.
- Define a prompt asset taxonomy that separates:
  - runtime canonical prompts
  - reference-only prompt library assets
  - governance/review prompt artifacts
- Define GitNexus enablement as an explicit prerequisite, not an assumed capability.
- Define phased migration rules so module boundaries can be tightened without one-shot repo reorganization.
- Define future-project skeleton extraction as a required end state once the current repo stabilizes.

## Impact
- Affected specs:
  - `system/module-navigation-architecture`
  - `system/gitnexus-architecture-indexing`
  - `prompt_engine/runtime-prompt-asset-registry`
- Affected code/systems:
  - backend service ownership and path discoverability
  - frontend route and API ownership mapping
  - prompt/runtime asset lookup
  - task registry and governance artifact placement
  - future project scaffolding
