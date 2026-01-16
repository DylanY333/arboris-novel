# P3→P4 Governance Audit Index v1 (SSOT Index)

Status: FROZEN INDEX
Purpose: Provide a single page to locate all governance SSOT + evidence packs and re-verify quickly.

---

## Scope (FROZEN)

### P3 Advice→Action Governance (BLOCKING)
- NS-UX-205 .. NS-UX-212

### P4 Phase 0 Advice Enablement Governance (BLOCKING)
- NS-UX-213 .. NS-UX-215

---

## Canonical Evidence Packs (Repo-local)

### P4 policy pack (normalized)
- artifacts/evidence/NS-UX-P4-213-215.policy_pack_v1.normalized.stdout.txt

### P3+P4 combined policy pack (normalized)
- artifacts/evidence/NS-UX-P3-P4-205-215.policy_pack_v1.normalized.stdout.txt

### P3+P4 combined meta full output (raw)
- artifacts/evidence/NS-UX-P3-P4-205-215._meta_full.stdout.txt

---

## Canonical Verification (ONE command)

Run:

bash scripts/guards/ns_ops_p3_p4_policy_pack_smoke_v1_run_all.sh; echo "exit=$?"

Expected (PASS):
- POLICY_NSUX205=PASS ... POLICY_NSUX212=PASS
- POLICY_NSUX213=PASS ... POLICY_NSUX215=PASS
- exit=0

---

## Commit References (manual fill-in)

Fill these after merge / branch sync (do not guess):

- NS-UX-213/214/215 meta wiring + evidence commit: <769ed54>
- P4 normalized pack commit: <cd74fd5>
- P3+P4 normalized pack commit: <f55b108>

(Use: git log --oneline -n 20 -- artifacts/evidence docs/contract)

---

## Change Owner
- System: Novel System Governance
- Phase: P3 locked, P4 Phase 0 locked
