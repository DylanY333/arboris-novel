# GitNexus Enablement Runbook v2

## Scope
- Canonical repo: `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced`
- Goal: make GitNexus indexing reproducible for the Novel System repo without relying on manual one-off installs or hand-maintained dependency maps.

## Hard Facts
- `gitnexus` was not preinstalled on macA.
- macA default `node` was `v24.11.1`; GitNexus installation attempts through that default path were not reliable.
- macA already has `~/.nvm/versions/node/v22.16.0`.
- GitNexus `analyze` does more than build `.gitnexus/`:
  - appends or updates a GitNexus section in `AGENTS.md`
  - creates or updates `CLAUDE.md`
  - installs `.claude/skills/gitnexus/`
  - registers the repo in `~/.gitnexus/registry.json`
- Novel System root `AGENTS.md` is already managed by OpenSpec. GitNexus must not become a silent owner of that file.

## Resolved Enablement Blockers

### 1. Node pinning
- Required runtime: `~/.nvm/versions/node/v22.16.0/bin`
- Reason: default Node 24 path was not the stable installation path for GitNexus on macA.

### 2. C++ header path
- Required export:
  - `CPLUS_INCLUDE_PATH=$(xcrun --show-sdk-path)/usr/include/c++/v1`
- Evidence:
  - plain `clang++` could not compile `#include <functional>`
  - compile succeeded only after explicitly injecting the SDK C++ include path
  - `tree-sitter-kotlin@0.3.8` install succeeded under the same exported path

### 3. Repo side-effect containment
- GitNexus `analyze` is allowed to create:
  - `.gitnexus/`
  - `~/.gitnexus/registry.json`
- GitNexus `analyze` is **not** allowed to leave persistent repo-navigation mutations in the canonical repo without review:
  - root `AGENTS.md`
  - `CLAUDE.md`
  - `.claude/skills/gitnexus/`
  - opportunistic `.gitignore` edits
- This is enforced by the repo wrapper, which snapshots and restores those surfaces around `analyze`.

## Single Entrypoint
- Wrapper:
  - `scripts/tools/gitnexus_enablement_entry_v1.sh`

### Supported commands
- `bootstrap`
- `status`
- `analyze [repo_root] [--force]`
- `list`
- `clean [repo_root] [--force]`

## Bootstrap Contract
- Install root:
  - `~/.cache/gitnexus-cli/1.4.1`
- Global registry:
  - `~/.gitnexus/registry.json`
- Repo index:
  - `<repo_root>/.gitnexus/`

## Analyze Contract
`analyze` is considered successful only if all of the following are true:
1. `<repo_root>/.gitnexus/meta.json` exists
2. `~/.gitnexus/registry.json` exists
3. `meta.json.repoPath` matches the canonical repo root
4. registry contains the canonical repo root
5. root `AGENTS.md`, `CLAUDE.md`, `.claude/skills/gitnexus`, and `.gitignore` are restored to their pre-run state

## First Commands to Use
```bash
cd /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced
bash scripts/tools/gitnexus_enablement_entry_v1.sh bootstrap
bash scripts/tools/gitnexus_enablement_entry_v1.sh analyze
bash scripts/tools/gitnexus_enablement_entry_v1.sh status
bash scripts/tools/gitnexus_enablement_entry_v1.sh list
```

## What This Enables
After index creation, GitNexus becomes the preferred architecture truth-enrichment layer for:
- StoryEngine caller/callee tracing
- Orchestrator flow discovery
- PromptEngine dependency mapping
- Worldbook downstream impact analysis
- WritingDesk / OpenClaw execution-flow discovery

## Current Limitations
- The current Codex-session MCP server may still show `repos: []` until its own GitNexus server process reloads. CLI indexing success and current-session MCP visibility are separate states.
- Direct canonical indexing on this repo is still noisy for broad concept searches because GitNexus 1.4.1 does not treat `artifacts/` as a default ignored directory.
- Broad queries such as `query "story engine"` can return generated repo copies under `artifacts/.../repo/...` alongside real runtime code.
- If query noise remains unacceptable for module navigation, move to the fallback mirror index path from `docs/arch/gitnexus_enablement_decision_v1.md` and index a curated runtime mirror.

## What It Does Not Change
- GitNexus does not replace the module registry.
- GitNexus does not replace OpenSpec.
- GitNexus does not become the authoritative source over the canonical repo.
- Generated evidence and release artifacts remain outside runtime module ownership.
