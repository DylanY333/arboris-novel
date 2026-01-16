# Change: FACTORY-100 Auto Fix-Job Emitter v1

## Intent
Define the minimal scope and acceptance for emitting Codex fix-job packets when
Factory emits FAIL, without implementing runtime changes yet.

## Scope
- Only FAIL -> `codex_fix_jobs` emitter; no FACTORY-101/102 follow-ons.
- Deterministic job_id and filename generation from input content.
- Atomic write via tmp + rename (and fsync if available).
- Must include handling for `REASON_CODE=CODEX_PASTE_REQUEST_FORBIDDEN`.

## Out of Scope
- No dashboard changes.
- No task registry updates.

## Dependencies
- `docs/mswea/contracts/codex_job_packet_ssot_v1.md` (FACTORY-098).
- `docs/mswea/contracts/taskcard_renderer_ssot_v1.md` (FACTORY-099).
- `docs/mswea/contracts/factory_guard_exec_policy_v1.md` (pytest coverage bypass).

## Acceptance
- Script-only guard `scripts/guards/factory_100_auto_fix_job_emitter_v1_run_all.sh`
  passes; if pytest is invoked, it bypasses coverage gate via `-o addopts=` or
  `PYTEST_ADDOPTS`.
- Fix-job packets conform to FACTORY-098 and include
  `CODEX_PASTE_REQUEST_FORBIDDEN` handling per FACTORY-099.

## Governance
- OpenSpec gate enforced per `AGENTS.md` rule:
  "Always open `@/openspec/AGENTS.md` when the request introduces new
  capabilities."
