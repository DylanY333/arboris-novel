# NS-PE-909 E2E Dependencies SSOT v1 (Snapshot-only)

This SSOT freezes the E2E dependencies for Module 6 minimal loop.

MODE TOKENS (rg-hittable):
LLM_INVOKE_MODE: SNAPSHOT_ONLY
EVAL_PREVIEW_MODE: SNAPSHOT_EVALUATOR_CONTEXT_ONLY

Rules:
- No LLM invocation is permitted in v1.
- No evaluator invocation is permitted in v1.
- No payload_v3 writes are permitted in v1.
