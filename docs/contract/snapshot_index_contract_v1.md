# Snapshot Index Contract v1 (SSOT, READ-ONLY)

## Canonical Path (MUST)
- `snapshot_index.json` MUST reside at: `data/snapshots/snapshot_index.json`.

## Ownership (MUST)
- Producer (NS-PE-910/911 renderer) MUST write/append-only.
- Consumer (WritingDesk) MUST read-only.
- UI/consumer MUST NOT write to the index.

## Schema (MUST)
Top-level:
- version: string (e.g., "v1")
- snapshots: list[SnapshotIndexEntry]

SnapshotIndexEntry fields (MUST):
- snapshot_id: string
- snapshot_sha256: string
- created_at: string (ISO8601)
- relative_path: string (points to snapshot body)
- producer_task_id: string (e.g., NS-PE-911-E2E-FullLoop-v1)

## Ordering Rule (MUST)
- `snapshots` MUST be ordered by created_at descending.

## Error Handling (MUST)
- Missing index → consumer MUST show N/A (no fallback scan).
- Version mismatch → consumer MUST show version_mismatch (no guessing).

## Compatibility (MUST)
- v1 MAY add new fields (forward-compatible), but MUST NOT remove required fields.
