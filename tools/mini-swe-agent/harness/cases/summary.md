# HellLoop Case Library v1 Summary

Scanned repo: /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced
Evidence files: 154

## Top Cases
- CASE-SSOT-001 | hits=68 | gate=warn
- CASE-OPEN-001 | hits=44 | gate=block
- CASE-SCOPE-001 | hits=44 | gate=block
- CASE-WORKSPACE-001 | hits=43 | gate=warn
- CASE-EVID-001 | hits=29 | gate=warn
- CASE-DETER-001 | hits=20 | gate=warn
- CASE-JOB-001 | hits=3 | gate=warn
- CASE-GUARD-001 | hits=1 | gate=warn
- CASE-RETRY-001 | hits=1 | gate=block
- CASE-SEM-001 | hits=1 | gate=human_review

## Common Root Causes
- Scope drift and forbidden path edits
- Incomplete or truncated evidence output
- SSOT drift and OpenSpec gate misses
- Non-deterministic outputs and retry runaway
- Semantic risks (hardcodes, deleted tests)

## Recommended Gate Levels
- auto_fail: block on scope violations, OpenSpec gate misses, retry runaway
- auto_warn: flag evidence truncation, non-determinism, workspace issues
- human_review: semantic risks requiring judgment
