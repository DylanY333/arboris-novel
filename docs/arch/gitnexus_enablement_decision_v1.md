# GitNexus Enablement Decision v1

## Decision
- Status: `REQUIRED_PREREQUISITE`
- GitNexus is approved as an architecture truth-enrichment tool for Novel System.
- GitNexus is not yet an active source of truth because the canonical repo is not currently indexed and no macA `gitnexus` binary was available during baseline.

## Evidence
- MCP state showed no indexed repositories for Novel System.
- macA runtime check showed:
  - `gitnexus` binary missing
  - `npx` available
  - Node available

## What GitNexus Must Be Used For
Once enabled, GitNexus will be used to:
1. verify caller/callee structure for high-value modules
2. validate module registry dependency edges
3. expose architecture processes for:
   - StoryEngine
   - Orchestrator
   - PromptEngine
   - Worldbook
   - WritingDesk/OpenClaw

## What GitNexus Must Not Be Used For
- It must not replace the architecture spec.
- It must not become the canonical source of truth over the macA repo.
- It must not silently override registry decisions when the repo and graph diverge.

## Enablement Options

### Option A: Index the canonical repo directly on macA
Pros:
- zero mirror drift
- direct graph against canonical code

Cons:
- requires macA tooling install and maintenance

### Option B: Build a read-only mirror index
Pros:
- isolates indexing tooling from canonical runtime environment
- easier to maintain dedicated analysis node

Cons:
- must explicitly track mirror freshness
- can never be mistaken for the canonical source

## Chosen Direction
- Preferred: Option A if lightweight enablement is acceptable on macA.
- Fallback: Option B with explicit freshness and authority rules.

## Acceptance
GitNexus enablement is complete only when:
1. the canonical repo or approved mirror is indexed
2. the five mandatory architecture flows are queryable
3. the module registry can be cross-checked against graph truth
