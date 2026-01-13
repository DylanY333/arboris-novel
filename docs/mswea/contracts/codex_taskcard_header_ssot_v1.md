# Codex TaskCard Header SSOT v1

Header block (exact tokens, appear once):
TASKCARD_HEADER_BEGIN
TASK_ID=<...>
MODE=<TASKCARD_EXEC_IMPL|TASKCARD_EXEC_GOV_SSOT|REGISTRY_INGEST_PLAN>
TASKCARD_HEADER_END

Scope lock block (exact tokens, appear once):
SCOPE_LOCK_BEGIN
<repo-relative-path>
SCOPE_LOCK_END

Hard rules:
- The header and scope tokens shown above must each appear exactly once.
- The tokens must not appear inside examples or code blocks.
- Missing or repeated tokens cause the TaskCard to fail validation.
- Scope must be read only from the scope lock block and never inferred.
SSOT_RULE_HEADER_SCOPE_COUNT_EXACTLY_ONCE=1
SSOT_RULE_NO_CODE_FENCE_TOKENS=1
