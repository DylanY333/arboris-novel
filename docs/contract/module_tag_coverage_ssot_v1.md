# Module ↔ Tag Coverage SSOT v1 (Governance)
Status: FROZEN (Contract)
Purpose: Define minimum tag coverage expectations per module for governance observability.

## Principles (MUST)
- Coverage validation is deterministic and rule-based.
- This SSOT does NOT require historical backfill; it reports gaps only during observation period.
- Blocking upgrades (if any) MUST be decided explicitly in a later SSOT revision.

## Coverage Rules (MUST)
- Tags are first mapped to modules using: docs/contract/tag_to_module_mapping_v1.md
- A "coverage gap" exists when a module has fewer than MIN_TAGS tags mapped to it.
- Unknown tags are blocked upstream by TAGMAP blocking gate (UNMAPPED_TAGS must be 0).

## Module Coverage Requirements (v1)
### Global defaults
- MIN_TAGS_DEFAULT = 1
- MIN_TAGS_STRICT = 2 (used only where noted)

### Module 1 (Data / Ingest)
- MIN_TAGS = MIN_TAGS_DEFAULT
- Expected families (informational): NS-DATA-*, NS-INGEST-* (if used)

### Module 2 (Template Layer)
- MIN_TAGS = MIN_TAGS_DEFAULT
- Expected families (informational): NS-TPL-*, NS-TEMPLATE-*

### Module 3 (Orchestrator / RAG)
- MIN_TAGS = MIN_TAGS_STRICT
- Expected families: NS-RAG-*, NS-RAG-920-*

### Module 4 (StoryEngine)
- MIN_TAGS = MIN_TAGS_STRICT
- Expected families: NS-SE-*, NS-SE-930-*

### Module 5 (Evaluator)
- MIN_TAGS = MIN_TAGS_DEFAULT
- Expected families: NS-EVAL-*

### Module 6 (PromptEngine)
- MIN_TAGS = MIN_TAGS_DEFAULT
- Expected families: NS-PE-*

### Module 7 (Character)
- MIN_TAGS = MIN_TAGS_DEFAULT
- Expected families: NS-CHAR-*

### Module 8 (Worldbook)
- MIN_TAGS = MIN_TAGS_DEFAULT
- Expected families: NS-WB-*

### Module 9 (Debug / Trace)
- MIN_TAGS = MIN_TAGS_DEFAULT
- Expected families (informational): NS-DBG-*, NS-GX-* (if used)

### Module 10 (DBQA)
- MIN_TAGS = MIN_TAGS_DEFAULT
- Expected families: NS-QA-DB-*

### Module 11 (Governance)
- MIN_TAGS = MIN_TAGS_DEFAULT
- Expected families: NS-GOV-*, NS-OPS-*, NS-SYS-*, CLOSE/*, mswea-*

### Module 12 (WritingDesk)
- MIN_TAGS = MIN_TAGS_DEFAULT
- Expected families: NS-UX-*

## Observation Mode Output (MUST)
Validator MUST print:
- MODULE_<N>_TAG_COUNT=<count>
- MODULE_<N>_MIN_TAGS=<min>
- MODULE_<N>_COVERAGE=PASS|GAP
- GAP_MODULES=<n>
- GAP_LIST_BEGIN ... GAP_LIST_END
