# DEV-wide Mechanization Registry SSOT v1

## Purpose & Non-Goals
This registry is the single source of truth for all DEV-wide executable mechanization entrypoints and their governance bindings. It exists to make TaskCards executable only when their referenced entrypoints are registered and governed. It does not replace repo-local docs, execute tools, or store runtime data.

## Canonical Keys & Schema
Each registry entry MUST be a structured record with stable keys. The schema below defines the canonical keys and the expected meaning of each field.

## Categories (enum)
- guard
- tool
- runner
- service
- adapter
- policy_doc

## Required Fields (MUST)
- module_id: stable identifier for the entry; immutable once published.
- category: one of {guard, tool, runner, service, adapter, policy_doc}.
- entrypoint_path: repo-relative path to the executable entrypoint or doc.
- how_to_run: exact command or invocation pattern used by TaskCards.
- pass_fail: deterministic criteria (exit codes and/or required stdout markers).
- evidence: files or stdout sections that prove execution (paths or markers).
- depends_on: required env vars, tokens, roles, or external prerequisites.
- owner_role: execution role, constrained to MAC_A_FACTORY or MAC_B_PLANE.
- governed_by: contract/governance doc path that binds behavior and limits.

## DEV-wide Scope & Multi-Repo Policy
The registry governs DEV-wide mechanization across canonical repos. An entry MAY live in any repo, but it MUST be listed here when referenced by any TaskCard executed in the factory flow. Repo-local registries are not authoritative unless mirrored in this SSOT.

## Runtime-only Entries Policy
Runtime-only services or ad-hoc local commands are not allowed as registry entries. Only stable, reproducible entrypoints with documented pass/fail and evidence are permitted. Temporary or experimental commands MUST NOT be referenced by TaskCards.

## Governance Binding Rules
- Any TaskCard-referenced entrypoint MUST exist in this registry.
- If an entry is missing or incomplete, the TaskCard is not executable (Hard Stop).
- The governed_by path MUST be resolvable within the canonical repo or the declared source repo.
- The owner_role MUST match the execution environment specified in the TaskCard.

## Registry JSON Block (v1)
```json
{
  "version": "v1",
  "entrypoints": {
    "sealed_result_payload_v1.py": {
      "path": "scripts/tools/sealed_result_payload_v1.py",
      "role": "MAC_A_FACTORY",
      "purpose": "Generates sealed payload evidence for TaskCards."
    },
    "emit_sealed_payload_v1.sh": {
      "path": "scripts/tools/emit_sealed_payload_v1.sh",
      "role": "MAC_A_FACTORY",
      "purpose": "Shell wrapper that emits a sealed payload for downstream checks."
    },
    "plane_writeback_v1.py": {
      "path": "scripts/tools/plane_writeback_v1.py",
      "role": "MAC_B_PLANE",
      "purpose": "Writes sealed results to the Plane API with guarded checks."
    },
    "idempotency_drift_check_v1.py": {
      "path": "scripts/tools/idempotency_drift_check_v1.py",
      "role": "MAC_A_FACTORY",
      "purpose": "Validates idempotency and detects repo drift."
    }
  }
}
```

## Seal Statement (v1)
This SSOT is sealed as the authoritative DEV-wide mechanization registry. Any TaskCard that bypasses this registry violates governance and must fail guard validation.
