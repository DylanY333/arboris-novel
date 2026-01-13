# Factory Codex Result Intake v1

This runbook documents the print-only usage for intaking codex result packets
and running mechanical guards only. It does not execute commands on your behalf.

## Preconditions

- Repo root is the current working directory.
- `python3` and `bash` are available in PATH.
- `FACTORY_ROOT` is a writable absolute path.

## Command

```
python3 scripts/tools/mswea_factory_codex_result_intake_v1.py \
  --factory-root "/abs/factory/root" \
  --guards-root "/abs/guards/root"
```

## Inputs

- Codex results: `<FACTORY_ROOT>/decision_inbox/codex_results/*.result.json`
- Guard scripts: `<GUARDS_ROOT>/{mswea_factory_080..084,mswea_factory_088}*.sh`

## Output

- PASS results: `<FACTORY_ROOT>/decision_outbox/codex_results_pass/`
- FAIL results: `<FACTORY_ROOT>/decision_outbox/codex_results_fail/`

## Machine-readable stdout

- `RESULT=PASS|FAIL`
- `REASON_CODE=...`
- `RESULTS_FOUND=...`
- `RESULTS_PASS=...`
- `RESULTS_FAIL=...`

## Failure modes

- `taskcard_missing`, `diff_missing`, `output_missing`: input payload incomplete.
- `forbidden_path`, `scope_lock_violation`, `output_contract_violation`: guard failures.
- `guard_missing`: expected guard script missing.
- `governance_batch_fail`: governance batch gate failed.

## Safety

- The tool only reads from `decision_inbox/codex_results/` and writes to
  `decision_outbox/codex_results_pass/` or `decision_outbox/codex_results_fail/`.
- It never writes `decision_inbox/seal_requests/` or any `*.ready.json`.
