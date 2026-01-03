# NS-AUTO-002 Queue Runner v1

This runner scans `artifacts/inbox/**` and produces queued task-candidate JSON files under
`artifacts/task_queue/`.

## What it does
- Classifies inbox items using the routing v1 minimal rules (filename + content signals)
- Emits `*.json` task candidates (append-only)
- Is idempotent via `canonical_key` de-dup

## What it does NOT do
- Does NOT execute tasks
- Does NOT call mini SWE agent
- Does NOT create PRs
- Does NOT run `git commit/push/merge`
- Does NOT write to `.git/**` or `openspec/**`

## Usage
From repo root:

```bash
python3 scripts/auto/queue_runner_v1.py
```

Optional flags:

```bash
python3 scripts/auto/queue_runner_v1.py --dry-run
python3 scripts/auto/queue_runner_v1.py --inbox-dir artifacts/inbox --task-queue-dir artifacts/task_queue
```

Outputs:
- `artifacts/task_queue/auto-<timestamp>-<hash>.json`

## PR Drafting v1
The PR drafter reads `artifacts/task_queue/*.json` and writes proposal-only drafts to
`artifacts/pr_drafts/`. It does not create or merge PRs, and does not run any git commands.

```bash
python3 scripts/auto/pr_drafter_v1.py
```

## De-dup Semantics
Entry-level de-dup is the SSOT and is enforced via the canonical index (`artifacts/canonical_index/index.json`).
Downstream skips in queue/pr drafter are output idempotency only and must not be treated as semantic de-dup.
