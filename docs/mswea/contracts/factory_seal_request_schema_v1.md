# Factory Seal Request Schema v1

Required fields:
- request_id (string)
- repo (string)
- git_station_root (string)
- source_branch (string)
- merge_chain (list[string], must include "main")
- tag.name (string)
- tag.message (string)
- guards (list[string], field must exist)

Rules:
- request_id is the idempotency key.
- Requests MUST NOT execute git operations.
