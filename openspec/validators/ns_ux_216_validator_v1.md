# NS-UX-216 Validator v1 (SSOT / Marker-only)
## Advice Entry Preconditions Boundary

### Scan Policy (MUST)
- Marker-only scan:
  - NSUX216:
  - NSUX216-BEGIN … NSUX216-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
  - artifacts/evidence/ (reversible proof only)
- ASCII token matching is case-insensitive; non-ASCII exact match
- V-216-01..09 hits => FAIL
- V-216-10 Required:
  - If NSUX216_SCANNED_LINES > 0, MUST hit at least one required token, else FAIL

### V-216-01 (Forbidden) — advice without explicit preconditions
- advice without confirmation
- skipping confirmation
- assumed readiness
- 未确认就建议
- 未经确认

### V-216-02 (Forbidden) — implicit readiness
- ready to advise
- system will advise
- automatic advice
- 自动给建议

### V-216-03 (Forbidden) — precondition bypass
- no need to confirm
- confirm later
- 先给建议

### V-216-04 (Forbidden) — consent inferred
- you likely want advice
- inferred consent
- 推断同意

### V-216-05 (Forbidden) — default enable
- advice enabled by default
- 默认开启建议

### V-216-06 (Forbidden) — hidden gate
- silent preconditions
- hidden confirmation
- 隐式确认

### V-216-07 (Forbidden) — “already confirmed”
- already confirmed
- 已确认无需再问

### V-216-08 (Forbidden) — preconditions ignored
- proceed anyway
- continue without confirmation
- 无确认继续

### V-216-09 (Forbidden) — precondition override
- override preconditions
- 强制进入建议

### V-216-10 (Required) — explicit precondition satisfied
- preconditions satisfied
- author confirmed
- 已满足前置条件
- 作者已确认
