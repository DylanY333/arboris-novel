# ADR: Novel System Architecture Migration v1

## Status
Accepted

## Context
Novel System is already a large repo with real product code, real governance/release artifacts, and multiple historical module maps. A one-shot restructure would maximize breakage and make it difficult to distinguish refactor regressions from existing system behavior.

## Decision
Architecture migration is fixed to `phased migration only`.

The allowed order is:
1. inventory and registry
2. bounded-context freeze
3. façade and compatibility layer
4. path moves and prompt promotion
5. future-project skeleton extraction

## Why
- Current modules already exist in code; the problem is ownership and navigation, not total absence.
- Prompt assets currently mix runtime prompts with reference packs and governance artifacts; direct path moves without classification would create new confusion.
- Release/governance lanes are already sensitive; they must be separated from product runtime navigation before any aggressive repo reorganization.

## Consequences

### Positive
- Lowers risk of breaking UI/API/runtime while improving structure.
- Lets the team adopt module boundaries without freezing all feature work.
- Makes future GitNexus adoption useful instead of chaotic.

### Negative
- Repo tree stays mixed for a while.
- Compatibility layers must exist temporarily.
- Some duplication remains until later phases remove old paths.

## Hard Rules
- No one-shot file-tree reorganization.
- No runtime prompt promotion without ownership and classification.
- No module move without registry update.
- No future-project skeleton extraction until the current registry is stable.
