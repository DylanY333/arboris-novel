# Factory Codex Governance Fixtures Runbook v1

## Purpose
Run the governance fixtures gate for Codex guards 080-084.

## Command
```
./scripts/guards/mswea_factory_086_impl_001_v1_run_all.sh
```

## Expected PASS Output
- TASK_ID=FACTORY-086-IMPL-001
- POLICY_FACTORY_086_IMPL_001=PASS
- exit=0

## Notes
- Invokes pytest: tools/mswea/tests/test_mswea_factory_codex_governance_fixtures_v1.py
- Uses fixtures in tools/mswea/tests/fixtures/codex_governance/
