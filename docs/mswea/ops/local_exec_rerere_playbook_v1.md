# MSWEA Local Exec Rerere Playbook (v1)

## Goal
Enable Git rerere in the local Git Station so repeated conflict resolutions can be reused safely.

## Preconditions
- Git Station clone exists (default: `~/Dev/GitStation/arboris-novel-gitstation`).
- You have write access to the Git Station `.git` directory.

## Enable rerere
Run the helper script (preferred):

```bash
scripts/tools/mswea_gitstation_enable_rerere_v1.sh
```

Optional: specify a custom Git Station path:

```bash
scripts/tools/mswea_gitstation_enable_rerere_v1.sh /path/to/git-station
```

## Verify
From the Git Station repo:

```bash
git -C ~/Dev/GitStation/arboris-novel-gitstation config rerere.enabled
```

Expected output:

```
true
```

## Notes
- This playbook only toggles `rerere.enabled` in the Git Station clone.
- No sudo is required.
