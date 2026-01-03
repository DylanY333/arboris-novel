# Guard Scripts Executable Policy SSOT v1

## Purpose
Freeze a uniform executable policy for guard scripts so they run consistently across local and CI environments without relying on explicit `bash` invocation.

## Rules
- All `scripts/guards/*.sh` files MUST have the executable bit set.
- All `scripts/guards/*.sh` files MUST begin with `#!/usr/bin/env bash` as the first line.
- Guidance and documentation MUST use the canonical execution form: `./scripts/guards/<guard>.sh`.

## Enforcement
- Any new guard without executable bit or missing shebang is a Governance FAIL.
- Any guidance that recommends `bash scripts/guards/<guard>.sh` as the default path is a Governance FAIL.

## Examples
- Correct:
  - `./scripts/guards/ns_auto_002_queue_runner_v1_run_all.sh`
  - First line: `#!/usr/bin/env bash`
- Incorrect:
  - `bash scripts/guards/ns_auto_002_queue_runner_v1_run_all.sh`
  - Missing shebang or non-executable guard script
