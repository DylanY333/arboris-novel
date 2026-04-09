# Codex CLI Capability Registry SSOT v1

- Owner: MAC_A
- Mode: Evidence-Driven / Fail-Closed / No-Guessing
- Round: Round2
- Updated (UTC): 2026-02-11T05:23:06Z

## Runtime Identity

- `type -a codex` resolution order:
  - `/Users/dylanyeh/bin/codex` (PATH wrapper; recursion/hang risk)
  - `/Users/dylanyeh/.nvm/versions/node/v22.16.0/bin/codex` (nvm binary)
  - `/Applications/Codex.app/Contents/Resources/codex` (app bundle binary)
- Verified execution binary (for capability checks): `/Users/dylanyeh/.nvm/versions/node/v22.16.0/bin/codex`
- CLI version evidence: `codex-cli 0.98.0`
- MCP status evidence: `No MCP servers configured yet`
- Automation entrypoint precedence (MUST):
  1. `~/bin/codex-nvm`
  2. `/Users/dylanyeh/.nvm/versions/node/v22.16.0/bin/codex`
  3. `codex` from PATH is interactive-only fallback (not automation default)

## Codex Config

- Required `~/.codex` paths verified:
  - `~/.codex/config.toml`
  - `~/.codex/sessions/`
  - `~/.codex/skills/`
  - `~/.codex/sqlite/`
  - `~/.codex/log/`

## Installed Skills

- `~/.codex/skills/doc/SKILL.md`
- `~/.codex/skills/gh-address-comments/SKILL.md`
- `~/.codex/skills/gh-fix-ci/SKILL.md`
- `~/.codex/skills/imagegen/SKILL.md`
- `~/.codex/skills/notion-knowledge-capture/SKILL.md`
- `~/.codex/skills/notion-meeting-intelligence/SKILL.md`
- `~/.codex/skills/notion-research-documentation/SKILL.md`
- `~/.codex/skills/notion-spec-to-implementation/SKILL.md`
- `~/.codex/skills/pdf/SKILL.md`
- `~/.codex/skills/screenshot/SKILL.md`
- `~/.codex/skills/sora/SKILL.md`
- `~/.codex/skills/speech/SKILL.md`
- `~/.codex/skills/spreadsheet/SKILL.md`
- `~/.codex/skills/yeet/SKILL.md`
- `~/.codex/skills/.system/skill-creator/SKILL.md`
- `~/.codex/skills/.system/skill-installer/SKILL.md`

## Feature Status

Source: `codex features list` from nvm binary.

| Feature | Stage | Effective |
| --- | --- | --- |
| `shell_tool` | stable | true |
| `unified_exec` | stable | true |
| `exec_policy` | under development | true |
| `request_rule` | stable | true |
| `skill_mcp_dependency_install` | stable | true |
| `steer` | stable | true |
| `collaboration_modes` | stable | true |
| `personality` | stable | true |

## Execution Evidence

- `codex.invocation.txt`
  - evidence_path_pattern: `artifacts/w3_l2b/**/codex.invocation.txt`
- `codex.last_message.txt`
  - evidence_path_pattern: `artifacts/w3_l2b/**/codex.last_message.txt`
- `codex.exitcode.txt`
  - evidence_path_pattern: `artifacts/w3_l2b/**/codex.exitcode.txt`
- `confirm.receipt.json`
  - evidence_path_pattern: `artifacts/w3_l2b/**/confirm.receipt.json`

## Freeze Boundary

- This round only adds SSOT docs and guard.
- No existing execution-chain scripts are modified by this registry document.
- No codex-related files are deleted in this round.
- No speculative or future capability is declared.
