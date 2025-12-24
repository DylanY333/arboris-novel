# WritingDesk Consume Snapshot Canonical Paths SSOT v1 (Module 12)

This document freezes canonical storage/read entrypoints for WritingDesk snapshot consumption.

SSOT: naming and paths only. No behavior, no implementation.

## CANONICAL_SNAPSHOT_SOURCE

- snapshot_source: prompt_engine_snapshot_store_v1

## CANONICAL_READ_ENTRYPOINT

- read_entrypoint: backend/app/services/writingdesk/consume_snapshot_v1.py:read_snapshot_v1

## RED LINES

- MUST NOT invoke PromptEngine
- MUST NOT invoke Evaluator
- MUST NOT write back to payload_v3
- MUST NOT mutate snapshot content
