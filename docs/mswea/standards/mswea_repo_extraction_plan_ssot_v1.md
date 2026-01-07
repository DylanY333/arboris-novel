# MSWEA Repo Extraction Plan SSOT v1

## Scope

- Source subtree path: tools/mswea_dist
- Target repo name: mswea
- Target branch: main
- Versioning: tags like mswea-dist-vnext-0.1 map to mswea repo tag vnext-0.1

## Extraction Method

Use git subtree split (deterministic, history-preserving).

## Verification

After split, the standalone repo root MUST contain:
- VERSION
- README.md
- docs/standards/README.md
- docs/contracts/README.md
- docs/ops/README.md
- mswea_core/README.md
- guards/README.md
- bin/README.md
- tests/README.md
- adapters/README.md
- templates/README.md
