# Guard Manifest Schema v1

## Purpose
Define the canonical machine-readable guard manifest used by runner and meta-guards.

## Canonical Location
- Manifest SSOT: `docs/mswea/contracts/guard_manifest_v1.json`
- Schema reference: this document

## Schema
Top-level object fields:
- version (string, required): manifest version, e.g., "v1"
- generated_at (string, required): ISO-8601 timestamp
- guards (array, required): list of guard entries

Guard entry fields:
- guard_id (string, required): unique guard identifier
- task_ids (array[string], required): related task IDs
- module (string, required): module or domain tag
- mode (string, required): "blocking" or "observe"
- required_env (array[string], optional): required env variables or binaries
- expected_artifacts (array[string], optional): artifact paths or patterns
- description (string, optional): human-readable summary

## Semantics
- `mode=blocking` guards may block execution on failure.
- `mode=observe` guards may record findings without blocking.
- Runner and meta-guard tooling MUST use this manifest to build runlists.

## Validation Rules
- guard_id MUST be unique.
- task_ids MUST be non-empty.
- mode MUST be one of: blocking, observe.
