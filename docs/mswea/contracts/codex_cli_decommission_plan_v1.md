# Codex CLI Decommission Plan v1 (Freeze-Only)

- Owner: MAC_A
- Round: Round2
- Policy: Freeze-only. No delete. No execution-chain modification.

## Scope

This document tracks legacy or ambiguous Codex CLI entrypoints and marks freeze strategy only.

## Freeze Table

| Item | Reason | Freeze Strategy |
| --- | --- | --- |
| `~/bin/codex` wrapper | PATH recursion/hang risk | Mark as `legacy-wrapper`; forbidden for automation entrypoint |
| `~/.local/bin/codex` | Not present on MAC_A baseline | Mark as `stale`; do not adopt as default |
| Multiple codex binaries (`~/bin/codex`, nvm binary, app bundle binary) | Unclear runtime precedence if PATH-driven | Enforce explicit precedence policy in registry and automation scripts |

## Enforcement Notes

- Automation must use `~/bin/codex-nvm` or the absolute nvm codex binary.
- PATH wrapper entrypoint is forbidden for automation.
- This round does not delete or rewrite any existing binary/wrapper file.
