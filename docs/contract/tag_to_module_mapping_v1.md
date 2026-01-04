# Tag → Module Mapping SSOT v1 (Governance)
Status: FROZEN (Contract)
Purpose: Provide a deterministic mapping from Git tags to Novel System modules for governance reporting.

## Mapping Rules (MUST)
The first matching rule applies.

### Rule 1 — CLOSE/*
- Pattern: ^CLOSE/
- Owner: Module11 (Governance)
- Rationale: Local governance closure markers; not product modules.

### Rule 2 — mswea-*
- Pattern: ^mswea-
- Owner: Module11 (Governance/Tooling)
- Rationale: Mini SWE Agent toolchain release tags.

### Rule X1 — NS-DATA-*
- Pattern: ^NS-DATA-
- Owner: Module1 (Data / Ingest)

### Rule X2 — NS-TPL-*
- Pattern: ^NS-TPL-
- Owner: Module2 (Template Layer)

### Rule X3 — NS-DBG-*
- Pattern: ^NS-DBG-
- Owner: Module9 (Debug / Trace)

### Rule 3 — NS-RAG-*
- Pattern: ^NS-RAG-
- Owner: Module3 (Orchestrator / RAG)

### Rule 4 — NS-SE-*
- Pattern: ^NS-SE-
- Owner: Module4 (StoryEngine)

### Rule 5 — NS-PE-*
- Pattern: ^NS-PE-
- Owner: Module6 (PromptEngine)

### Rule 6 — NS-EVAL-*
- Pattern: ^NS-EVAL-
- Owner: Module5 (Evaluator)

### Rule 7 — NS-QA-DB-*
- Pattern: ^NS-QA-DB
- Owner: Module10 (DBQA)

### Rule 8 — NS-UX-*
- Pattern: ^NS-UX-
- Owner: Module12 (WritingDesk)

### Rule 9 — NS-GOV-* / NS-OPS-* / NS-SYS-* / GX-*
- Pattern: ^(NS-GOV-|NS-OPS-|NS-SYS-|NS-SYSTEM-|GX)
- Owner: Module11 (Governance)

### Rule 10 — NS-CHAR-*
- Pattern: ^NS-CHAR-
- Owner: Module7 (Character)

### Rule 11 — NS-WB-*
- Pattern: ^NS-WB-
- Owner: Module8 (Worldbook)

## Unknown Tags (MUST)
If a tag matches none of the above rules:
- Mapping result MUST be "UNMAPPED"
- Validator MUST report it (non-blocking during observation period).
