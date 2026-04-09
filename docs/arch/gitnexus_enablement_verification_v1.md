# GitNexus Enablement Verification v1

## Result
- Status: `ENABLED_WITH_DIRECT_INDEX_LIMITATIONS`
- Canonical repo index exists at:
  - `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/.gitnexus`
- Global registry exists at:
  - `~/.gitnexus/registry.json`

## Verified Facts
- Fixed install root:
  - `~/.cache/gitnexus-cli/1.4.1`
- Fixed runtime:
  - `node v22.16.0`
- Required C++ header override:
  - `CPLUS_INCLUDE_PATH=$(xcrun --show-sdk-path)/usr/include/c++/v1`
- Wrapper:
  - `scripts/tools/gitnexus_enablement_entry_v1.sh`

## Index Metadata
- `repoPath`:
  - `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced`
- `lastCommit`:
  - `0fc9ad77dbbc7f25871ff50bb1c52eedd06fef10`
- `indexedAt`:
  - `2026-03-15T10:29:12.482Z`
- `stats.files`:
  - `161538`
- `stats.nodes`:
  - `538310`
- `stats.edges`:
  - `1104809`
- `stats.communities`:
  - `28835`
- `stats.processes`:
  - `300`

## Verification Commands
```bash
cd /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced
/bin/bash scripts/tools/gitnexus_enablement_entry_v1.sh bootstrap
/bin/bash scripts/tools/gitnexus_enablement_entry_v1.sh analyze
/bin/bash scripts/tools/gitnexus_enablement_entry_v1.sh status
/bin/bash scripts/tools/gitnexus_enablement_entry_v1.sh list
```

## Verified Behaviors
- `bootstrap` is idempotent and resolves the GitNexus binary from the fixed tool cache.
- `analyze` creates `.gitnexus/meta.json` and registers the repo in `~/.gitnexus/registry.json`.
- Wrapper-managed side effects are restored:
  - root `AGENTS.md`
  - `CLAUDE.md`
  - `.claude/skills/gitnexus/`
  - `.gitignore`
- `status` reports the repo as `up-to-date`.

## Verified Limitations
- The current Codex-session MCP `list_repos` still returned `[]` after successful local indexing. That is a session/server refresh limitation, not a repo-index failure.
- Direct canonical query quality is not yet clean enough for broad architecture searches.

### Evidence
- CLI probe:
  - `gitnexus query "story engine" --repo arboris-novel-v1.1.0-enhanced --limit 3`
- Observed issue:
  - returned `artifacts/.../repo/backend/app/services/story_engine_service.py` copies alongside real runtime code
- Conclusion:
  - direct canonical index is usable for targeted status/context work
  - broad module-discovery queries still need a filtered mirror or tighter indexing boundary

## Operator Judgment
- GitNexus enablement is complete at the CLI/index layer.
- GitNexus enablement is not yet complete as a clean architecture-navigation substrate.
- The next architecture-quality step is a curated runtime mirror index or an equivalent path exclusion strategy.
