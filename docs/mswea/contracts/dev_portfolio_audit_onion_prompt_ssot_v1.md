# Dev Portfolio Audit Onion Prompt SSOT v1 (MAC_A First)

## Purpose

Define a deterministic, evidence-first prompt suite for Codex App portfolio audits on MAC_A.
This contract prevents misleading conclusions caused by artifact/worktree noise and wrapper/path shadowing.

## Global Rules (All Rounds)

- Read-only only. No file edits, installs, git writes, or Plane writes.
- Every claim must cite evidence (path, command output excerpt, or file existence).
- If not inspected, output `UNKNOWN`.
- If command behavior is ambiguous or errors, stop and report exact stderr/stdout excerpt.
- Prefer bounded scans and explicit exclusion rules.

## Round 0: Scope Lock (Mandatory)

### Goal

Define governance scope before scanning.

### Required Output

1. Scope Rules v1
2. Core Repo List (max 10) with evidence-backed rationale
3. Stop conditions when core scope is polluted by artifact clones

### Minimum Exclusions

- `**/artifacts/**`
- `**/sandbox_repo/**`
- `**/.tmp_repo_*/**`
- `**/_trash_dupes/**`
- `**/.git/**`

## Round 1: Core Repo Health (Core Only)

### Per-repo Table Fields

- repo_path
- origin_url
- branch_or_detached
- dirty_count
- ahead_behind
- last_commit_time
- has_ci
- has_docker
- has_py
- has_node
- size_hotspots_presence (`.venv`, `node_modules`, `artifacts`)

### Required Conclusions

- `Top Risks` with `P0/P1/P2`, evidence-backed only
- SSOT risk if one remote appears as multiple mainline candidates

## Round 2: Codex Runtime Identity (MAC_A Focus)

### Goal

Establish which Codex binaries are present, active, shadowed, or recursive.

### Required Evidence

- `type -a codex`
- `type -a codex-nvm` (if present)
- wrapper detection (e.g., recursive `exec codex "$@"`)
- timeout-protected `codex --version` and `codex --help`
- absolute nvm binary version check
- `codex mcp list`
- `codex features list` (summary only)
- `~/.codex` tree (max depth 2, no secret file content)
- `~/.codex/skills/**/SKILL.md` path inventory

### Stop Condition

If PATH-selected codex hangs but nvm absolute binary works, classify as `P0 wrapper shadowing risk`.

## Round 3: Execution Evidence Index (Reality, Not Docs)

### Allowed Evidence Files

- `codex.exitcode.txt`
- `codex.invocation.txt`
- `codex.last_message.txt`
- `confirm.receipt.json`
- `proposed.patch` / `*.patch` / `*.diff`

### Required Aggregation

`task_id | runs_count | has_confirm | has_exit | has_invocation | has_last_message | has_patch | latest_run_dir`

### Required Flags

- Golden examples (`evidence_complete=1`)
- Registry/artifacts drift if runs exist but task_id not in registry or WID map

## Round 4: Keep vs Decommission Freeze (No Deletion)

### Required Output

1. Keep List: W3-chain entrypoints in active use with evidence links
2. Decommission Freeze List: freeze-only candidates with risk and validation steps
3. Missing Capabilities: reconciler/scope guard/evidence gate/failure learning hook
4. Next tasks (max 5), highest ROI first

### Safety Rules

- Freeze only. No remove/delete recommendations.
- `ref_count=0` is not sufficient proof of dead code; include dynamic-call uncertainty.

## Default Output Envelope (Every Round)

1. `EVIDENCE_COMMANDS`
2. `EVIDENCE_OUTPUT`
3. `FINDINGS`
4. `RISKS / UNCERTAINTIES`
5. `NEXT ROUND PLAN`

