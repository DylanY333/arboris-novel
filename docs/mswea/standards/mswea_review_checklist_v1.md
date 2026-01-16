# MSWEA Review Checklist v1 (ci/finalized → main)

Use this checklist for deterministic PASS/FAIL review.

## 1) Scope & Forbidden Paths
- [ ] No changes under openspec/**
- [ ] No changes under backend/**
- [ ] No changes under .git/**
- [ ] Changes limited to the PR’s declared Allowed paths

## 2) Evidence (Script-only)
- [ ] Evidence is provided as stdout from a single guard command (or a small fixed list explicitly stated)
- [ ] Commands are copy-paste runnable
- [ ] Stdout includes clear PASS markers (exit=0) or explicit FAIL

## 3) Branch Role Semantics
- [ ] task/* contains candidate commits (human/agent)
- [ ] ci/finalized is CI-only writer for finalize/merge source
- [ ] main is only updated by merge batches (no direct finalize writes)
- [ ] No human-written finalize commits on ci/finalized

## 4) Artifacts Hygiene
- [ ] artifacts/** is not accidentally committed (unless explicitly whitelisted)
- [ ] If artifacts are committed, rationale and scope are documented

## 5) MSWEA-040 De-dup Contract (if applicable)
- [ ] Entry-level canonical_index is SSOT for de-dup
- [ ] Downstream “skip” logs are idempotency only (not semantic de-dup)
- [ ] Guard evidence shows ACCEPT → REJECT_DUP and index count=1 when relevant

## 6) Rollback Readiness
- [ ] Rollback instructions exist (revert merge commit)
- [ ] Risk level stated and justified

## PASS/FAIL Rule
- Any unchecked item in sections 1–3 ⇒ FAIL (block merge)
- Section 4–6 may be conditional but must be explicitly acknowledged
