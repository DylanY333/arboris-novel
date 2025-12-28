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

## Dry Sandbox QA Tests v1

Run the deterministic dry tests (no LLM) and write evidence under `.mswea/qa_runs/`.

```sh
cd tools/mini-swe-agent
./harness/guards/mswea_qa_002_run_all.sh
```

Outputs:

- `.mswea/qa_runs/<run_id>/summary.json`
- `.mswea/qa_runs/<run_id>/summary.md`
- `.mswea/qa_runs/<run_id>/cases/*` (per-case logs and evidence copies)
