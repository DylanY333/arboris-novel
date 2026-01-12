# Git Station Doctor Fix Runbook v1

## Purpose
Detect and auto-remediate common Git Station issues with deterministic outputs.

## Command
```
python3 scripts/tools/mswea_gitstation_doctor_fix_v1.py --repo-root /Users/dylanyeh/Dev/GitStation/arboris-novel-gitstation
```

## Output Format
Each check emits:
- CHECK_ITEM=...
- ACTION=FIXED|BLOCKED
- REASON_CODE=...
- FIX_SUMMARY=...
