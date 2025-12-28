## ADDED Requirements
### Requirement: WritingDesk Read-Only Snapshot Index API
The system MUST provide a read-only API endpoint that returns the snapshot index JSON from the canonical index path.

#### Scenario: Index exists
- **WHEN** the snapshot index file exists
- **THEN** the API returns HTTP 200 with the index JSON

#### Scenario: Index missing
- **WHEN** the snapshot index file does not exist
- **THEN** the API returns HTTP 404

### Requirement: WritingDesk Read-Only Snapshot-by-ID API
The system MUST provide a read-only API endpoint that returns snapshot content by snapshot_id using the index entry relative_path.

#### Scenario: Snapshot exists
- **WHEN** the snapshot_id exists in the index and the file exists on disk
- **THEN** the API returns HTTP 200 with the snapshot JSON

#### Scenario: Snapshot missing
- **WHEN** the snapshot_id is not found in the index
- **THEN** the API returns HTTP 404

#### Scenario: Snapshot file missing
- **WHEN** the snapshot_id exists in the index but the file does not exist
- **THEN** the API returns HTTP 404

### Requirement: Read-Only Enforcement
The API MUST NOT write, modify, or generate snapshot files or the snapshot index.

#### Scenario: Read-only access
- **WHEN** the API handles index or snapshot requests
- **THEN** no filesystem writes occur

### Requirement: WritingDesk Consume Uses API First
The WritingDesk consume client MUST prefer the API endpoints when available and remain read-only.

#### Scenario: API available
- **WHEN** the API endpoints are reachable
- **THEN** the client fetches index and snapshots via the API

#### Scenario: API unavailable
- **WHEN** the API endpoints are not reachable
- **THEN** the client MAY fall back to existing read-only behavior
