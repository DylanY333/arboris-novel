# Change: Add WritingDesk Read-Only Snapshot API v1

## Why
WritingDesk needs a runtime, read-only endpoint to fetch snapshot index and snapshot content without relying on filesystem paths or test mocks.

## What Changes
- Add read-only WritingDesk Snapshot API endpoints for index and snapshot-by-id.
- Require frontend consume to prefer the API when available.

## Impact
- Affected specs: writingdesk (new capability)
- Affected code: backend API router, WritingDesk consume client, backend tests
