## 1. Baseline and Inventory
- [ ] 1.1 Publish architecture inventory from the macA canonical repo, including runtime code counts, prompt asset layers, task registry inputs, and governance artifact surfaces.
- [ ] 1.2 Publish a machine-readable module registry draft with module ids, bounded contexts, runtime paths, prompt assets, contracts, UI surfaces, tests, and dependency edges.
- [ ] 1.3 Publish prompt asset classification, explicitly separating runtime canonical prompts, reference-only prompt library assets, and governance prompt artifacts.
- [ ] 1.4 Publish a GitNexus enablement decision with current blockers, prerequisite path, and fallback mirror indexing path.
- [ ] 1.5 Publish a migration ADR that fixes phased migration as the only allowed strategy for architecture refactor.

## 2. Architecture Freeze
- [ ] 2.1 Freeze the five bounded contexts as the only legal architecture navigation backbone.
- [ ] 2.2 Define high-value module ownership for Orchestrator, StoryEngine, PromptEngine, Worldbook, WritingDesk, and OpenClaw Assistant.
- [ ] 2.3 Define the rule that runner-era `docs/module_maps/*` are historical inputs, not standalone SSOT.
- [ ] 2.4 Define the rule that generated artifacts and review outputs cannot be the primary navigation surface for runtime modules.

## 3. Prompt and Contract Navigation
- [ ] 3.1 Define prompt ownership and runtime flow linkage for canonical prompt assets.
- [ ] 3.2 Treat missing engine overlay files as inventory gaps, not valid runtime prompt assets.
- [ ] 3.3 Define how `novel_engine_registry_v1.json`, `voice_registry_v1.json`, prompt overlays, manifests, and review packets link through the registry.

## 4. Tooling and Migration
- [ ] 4.1 Require GitNexus indexing for the canonical repo before architecture caller/callee validation is considered complete.
- [ ] 4.2 Define phased migration order: registry first, facades/adapters second, physical path moves later.
- [ ] 4.3 Define future-project skeleton extraction as a follow-up deliverable after current-module boundaries are stable.
