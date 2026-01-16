# P4 Phase 3 Close-out v1 (NSUX205–239)

## Canonical Index
- docs/contract/p4_governance_audit_index_v1.md

## Smoke Guard (single command)
- scripts/guards/ns_ops_p4_policy_pack_smoke_v1_run_all.sh

### Expected PASS
- prints PASS
- prints policy_pack=artifacts/evidence/NS-UX-P4-205-239.policy_pack_smoke_v1.stdout.txt
- exit=0
- meta guard includes:
  - POLICY_NSUX205=PASS
  - POLICY_NSUX216=PASS
  - POLICY_NSUX229=PASS
  - POLICY_NSUX233=PASS
  - POLICY_NSUX234=PASS
  - POLICY_NSUX239=PASS

## Notes
- artifacts/** may be gitignored; docs/** are canonical.
