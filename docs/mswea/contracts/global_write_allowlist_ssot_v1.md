# Global Write Allowlist SSOT (Phase 1, v1)

## Intent
- Provide a single, deterministic allowlist for all write surfaces in Phase 1 autonomy.
- Enforce fail-closed behavior: any path not explicitly allowed is rejected.
- Keep Novel system surfaces non-writable for Phase 1.

## Scope
- Applies to Phase 1 (Wave 1) autonomy tasks only.
- Covers repository writes, factory runtime writes, system-level writes, and MAC_B runner separation.
- Excludes Novel system code and assets entirely.

## Authoritative Allowlist Payload
```json
{
  "policy_id": "global_write_allowlist_ssot_v1",
  "phase": "1",
  "fail_on_unknown": true,
  "fail_on_blocked": true,
  "repo_allowlist": [
    "docs/mswea/contracts/*_ssot_*.md",
    "scripts/guards/_lib/*.sh",
    "scripts/guards/*_guard_*",
    "scripts/guards/*write*allowlist*.sh",
    "scripts/tools/plane_pull/*.sh"
  ],
  "factory_runtime_allowlist": [
    "factory_root/state/**",
    "factory_root/logs/**",
    "factory_root/receipts/**",
    "factory_root/dashboards/**"
  ],
  "scratch_allowlist": [
    "/tmp/close-loop-output/**",
    "/tmp/close-loop-evidence/**",
    "/tmp/close-loop-smoke-evidence/**"
  ],
  "system_allowlist": [
    "~/Library/LaunchAgents/**"
  ],
  "blocked_surfaces": [
    "**/novel_system/**",
    "**/Novel/**",
    "**/mswea_runner_surface/**",
    "**/*secret*",
    "**/*token*"
  ],
  "result_tokens": {
    "pass": "RESULT=PASS",
    "fail": "RESULT=FAIL"
  },
  "notes": [
    "Novel system writes are disallowed in Phase 1.",
    "MAC_B runner surface is write-protected from MAC_A.",
    "Token/secret material must never be written into the repo or artifacts.",
    "Any path not matching repo_allowlist, factory_runtime_allowlist, scratch_allowlist, or system_allowlist fails closed.",
    "Scratch allowlist is limited to close-loop artifacts under /tmp/close-loop-*."
  ]
}
```

## Operational Rules
- Allowlist patterns are anchored to repo root for repository paths and to the executing host for absolute paths.
- If a path matches a blocked surface, it fails even if it also matches an allowlist entry.
- Absence of input (no candidate write paths) is treated as a failure condition.
- Result tokens must be `RESULT=PASS` or `RESULT=FAIL`.

## Validation Responsibilities
- Guard implementations must:
  - Load and enforce the above payload deterministically.
  - Emit the policy id and `RESULT` token.
  - Provide a deterministic FAIL for synthetic forbidden paths (e.g., `/tmp/forbidden_test`).
- Policy owners must review any proposed expansion of patterns; additions require explicit justification and version bump.
