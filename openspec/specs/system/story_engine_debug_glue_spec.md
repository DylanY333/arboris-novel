# StoryEngine Debug Glue Specification v1

## Purpose
- Document StoryEngine debug snapshot glue for payload_v3 without redefining evaluator schemas; focus on passthrough guarantees for debugging surfaces.

## ADDED Requirements
### Requirement: DebugGlue-EvaluatorContext-Canonical-Reference
StoryEngine debug serialization MUST consume and emit `evaluator_context` exactly as frozen in `openspec/specs/eval/evaluator_v1_spec.md`; debug tooling SHALL NOT rename or restructure the canonical fields, and MUST ignore any extra, non-canonical fields while preserving required ones. Canonical reference: NS-EVAL-001 Delta v1 in `openspec/specs/eval/evaluator_v1_spec.md`; this spec does not redefine the schema.

#### Scenario: Debug snapshot uses canonical schema
- **WHEN** Debug Glue writes `evaluator_context` into a debug_snapshot or UI payload
- **THEN** it SHALL copy the canonical object as-is, rely on required fields from the canonical spec, and ignore extra fields instead of inventing aliases or dropping required keys
