# MSWEA Distribution Scaffold (vNext)

This directory is a repo-internal scaffold that mirrors the future standalone
MSWEA distribution layout. It is not a separate git repository yet.

## Path Mapping Table

| Dist path | Current repo source | Notes |
| --- | --- | --- |
| tools/mswea_dist/docs/standards/ | docs/mswea/standards/ | Standards and governance specs |
| tools/mswea_dist/docs/contracts/ | docs/mswea/contracts/ | Contracts and schemas |
| tools/mswea_dist/docs/ops/ | docs/mswea/ops/ | Operational runbooks |
| tools/mswea_dist/mswea_core/ | tools/mswea/mswea_core/ | Core runtime modules |
| tools/mswea_dist/guards/ | scripts/guards/ | MSWEA guard entrypoints |
| tools/mswea_dist/bin/ | tools/mswea/bin/ | CLI utilities (e.g., mswea_init_v1.py) |
| tools/mswea_dist/tests/ | tools/mswea/tests/ | Test suite |
| tools/mswea_dist/adapters/ | tools/mswea/mswea_core/adapters/ | Adapter implementations |
| tools/mswea_dist/templates/ | tools/mswea/templates/ | Future template packs |

## How to consume (copy-based)

1) Copy `tools/mswea_dist/` into the target repo as `tools/mswea/`.
2) Copy `docs/mswea/` from this repo into the target repo.
3) Run the bootstrap: `python3 tools/mswea/bin/mswea_init_v1.py --project-root .`.

## How to consume (submodule)

1) Add the standalone MSWEA repo as a submodule at `tools/mswea/`.
2) Sync `docs/mswea/` separately (or via a docs submodule).
3) Run the bootstrap: `python3 tools/mswea/bin/mswea_init_v1.py --project-root .`.

## Project-local overlay (tools/mswea_project)

The project overlay lives in `tools/mswea_project/` and stores local config.
Use `mswea_init_v1.py` to create or refresh it per project.
