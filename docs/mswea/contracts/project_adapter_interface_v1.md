# Project Adapter Interface v1

## Purpose
Define the minimal adapter capabilities required to connect MSWEA to a project repo.

## Required Capabilities (MUST)
- repo_root_discovery
- scope_guard_command
- evidence_pack_command
- verify_command
- artifact_paths
- permissions_allowlist

## Adapter Responsibilities
- Provide stable paths for evidence output.
- Ensure commands are runnable from repo root.
- Enforce permissions allowlist for any execution.

## Forbidden Adapter Behaviors (MUST NOT)
- Hardcode core state machine logic.
- Modify core task state.
- Write to openspec/** or .git/**.

## Artifact Paths (MUST)
- changes.cached.patch
- evidence.stdout
- status.json
- handoff.json

## Evidence Command (ONE command)
The adapter MUST provide a single evidence_pack_command that produces the evidence stdout.
