# Guard Naming and Directory Standard v1

## Purpose
Define canonical guard locations, naming conventions, and output traceability for MSWEA and Novel System guards.

## Canonical Guard Root
- Canonical guard root: `scripts/guards/`

## Naming Conventions
### MSWEA Guards
- Pattern: `mswea_<phase>_<domain>_<nnn>_v<k>_run_all.sh`
- Example: `mswea_p3_impl_001_v1_run_all.sh`
- Example: `mswea_p4_impl_003_v1_run_all.sh`
- Pattern shorthand (for validation): `mswea__v_run_all.sh`

### Novel System Guards
- Existing `ns_*` guards remain valid.
- Any new `ns_*` guard MUST be registered in `docs/mswea/contracts/guard_manifest_v1.json`.

## TaskID and Guard Mapping Rules
- Each TaskCard MUST reference exactly one guard script in the Evidence Command Pack.
- The guard script MUST include the TaskID string in header output for traceability.

## Output Key Line Conventions (MUST)
- `POLICY_*=PASS|FAIL`
- `BLOCKED_BY_*=1` (if blocked)
- `exit=<code>` echoed by the outer command

## Directory Conventions (MUST)
- Guards MUST live directly under `scripts/guards/`.
- No nested subdirectories are allowed unless explicitly permitted by this standard.
- Allowed optional subdirectory: `scripts/guards/_templates/`.

## Drift Control (MUST)
- Any deviation requires a new TaskCard and a new standard version.
- `docs/mswea/contracts/guard_manifest_v1.json` is the authoritative index for discovery.

## Template (Compliant Skeleton)
```bash
#!/usr/bin/env bash
set -euo pipefail

TASK_ID="MSWEA-P4-STD-001"
echo "TASK_ID=${TASK_ID}"

# Guard logic here

POLICY_MSWEA_P4_STD_001=PASS

echo "POLICY_MSWEA_P4_STD_001=${POLICY_MSWEA_P4_STD_001}"
echo "exit=0"
```
