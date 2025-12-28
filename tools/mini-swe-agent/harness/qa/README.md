# HellLoop Case Library v1 Harvester

This harness scans a Novel System repo read-only and generates HellLoop case files
under `tools/mini-swe-agent/harness/cases/`.

## Usage

```sh
cd tools/mini-swe-agent
./harness/guards/mswea_qa_001_run_all.sh /path/to/novel-system-repo
```

## Outputs

- `harness/cases/CASE-*.yaml` - generated case files
- `harness/cases/index.yaml` - index of cases and evidence paths
- `harness/cases/summary.md` - summary report

## Notes

- The harvester reads evidence from `artifacts/`, `scripts/guards/`, and `openspec/`.
- The target repo is scanned read-only; no files are written to the repo.
