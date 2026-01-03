# Review Checklist — ci/finalized → ns-sys-agent-041-runner-bridge-v1

## 1) Scope & Paths
- [ ] No changes under openspec/**
- [ ] No changes under backend/**
- [ ] No changes under .git/**
- [ ] Changes limited to:
      scripts/auto/**, scripts/guards/**, scripts/ci/**,
      .github/workflows/**, docs/governance/**, .gitignore, PR template md

## 2) Governance Rules
- [ ] Agent did not commit/push/merge
- [ ] DONE marker rule is preserved (artifacts/task_done/<TASK_ID>.done)
- [ ] CI finalize is single-writer
- [ ] Dual-branch model present:
      task/* = candidate, ci/finalized = finalize only

## 3) CI Finalize De-dup
- [ ] If finalize commit already exists, script logs:
      SKIP_FINALIZE: <TASK_ID> already finalized at <sha>
- [ ] No repeated finalize commits created on rerun

## 4) Evidence
- [ ] NS-AUTO-002 guard PASS (stdout captured)
- [ ] NS-AUTO-003 guard PASS (stdout captured)

## 5) Rollback Readiness
- [ ] Revert plan is clear: revert commits or close package
