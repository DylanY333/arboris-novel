# Read-Latest P2 Validator v1 (SSOT)

Status: ACTIVE
Owner: Governance
Scope: WritingDesk Read-Latest (P2)
Type: Validator Spec (SSOT)

## V-2 Auto-behavior (Forbidden Patterns)
Validator MUST flag occurrences of auto-behavior language or symbols:
- autoSwitch
- forceSwitch
- autoSelect
- forceSelect
- autoFallbackToLatest
- forceLatest
- setSelectedSnapshotId(
- auto-switch

## V-3 Language Semantics (Forbidden Terms)
Validator MUST flag coercive/urgent terms in English and Chinese:
- recommended
- should
- must
- urgency
- 立即
- 马上
- 强制
- 強制

## V-6 P3 Leakage (Forbidden Terms)
Validator MUST flag P3 persuasion language:
- score
- ranking
- best version
- nudge
- persuasion
- compliance
