# Local Exclude Runbook v1

Purpose: Maintain a local-only untracked allowlist for `.local_tools/` without modifying the repo or `.gitignore`.

## Enable

```bash
python3 scripts/tools/mswea_local_exclude_install_v1.py --mode enable
```

## Disable

```bash
python3 scripts/tools/mswea_local_exclude_install_v1.py --mode disable
```

## Status

```bash
python3 scripts/tools/mswea_local_exclude_install_v1.py --mode status
```

## Guard Check

```bash
./scripts/guards/mswea_local_exclude_smoke_v1_run_all.sh
```

## Why This Is Local-Only

- Uses `.git/info/exclude`, which is stored inside the local `.git` directory and never committed.
- Does not modify `.gitignore` or any tracked repository files.

## FAQ

Q: Will this change show up in git status or commits?
A: No. `.git/info/exclude` is local-only and not tracked by git.

Q: Can I add other patterns?
A: No. v1 policy locks the allowlist to `.local_tools/` only.

Q: What happens if `.local_tools/` is untracked and exclude is not enabled?
A: The guard fails with reason `LOCALTOOLS_UNTRACKED_BLOCKING`.
