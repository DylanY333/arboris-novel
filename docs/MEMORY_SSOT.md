# Novel System — Memory SSOT (External Repo)

This project uses an external SSOT memory repo to store:
- frozen decisions (why we chose a path)
- snapshots (module status / SSOT freezes)
- roadmap notes / templates

## Memory repo location (local)
Default path:
- /Users/dylanyeh/Dev/Projects/novel-system-memory

## Quick commands (run in Terminal)
Latest items:
- (cd /Users/dylanyeh/Dev/Projects/novel-system-memory && ./scripts/query_memory.sh latest)

Find by slug:
- (cd /Users/dylanyeh/Dev/Projects/novel-system-memory && ./scripts/query_memory.sh slug <slug>)

Find by type:
- (cd /Users/dylanyeh/Dev/Projects/novel-system-memory && ./scripts/query_memory.sh type decision)

## Guardrails
- Memory repo is SSOT: do not edit indexed items silently; add a new item + re-index.
- Evidence must be terminal stdout (repo-local).
