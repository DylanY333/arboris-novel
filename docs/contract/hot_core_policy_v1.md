# Hot Core Policy SSOT v1 (READ-ONLY)

## Canonical Path (MUST)
- knowledge_hot_core/knowledge_index.json

## Index Schema (MUST be present per entry)
- id: string
- category: one of [outline, scene, revision, technique, knowhow]
- writing_moves: list[string]
- pattern_features: list[string]
- guardrails: list[string] (may be empty)
- source_refs: list[string]

## Selection Input Allowlist (payload_v3)
The prompt orchestrator MAY read only:
- payload_v3.template_context
- payload_v3.orchestrator_context
- payload_v3.evaluator_context
No other payload paths are allowed.

## Determinism Rule
Selection MUST be deterministic given the same payload_v3 input.
No random, no time, no external I/O.
