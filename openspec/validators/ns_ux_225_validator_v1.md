# NS-UX-225 Validator v1 (SSOT / Marker-only)
## Accept / Reject Semantics

### Scan Policy (MUST)
- Marker-only: NSUX225: / NSUX225-BEGIN..NSUX225-END
- Scan paths (ONLY): writingdesk/chat/services + backend/app/services + artifacts/evidence
- V-225-01..09 => FAIL
- V-225-10 required if scanned>0

### V-225-01 (Forbidden) — attitude-only accept
- sounds good
- i like this
- ok i will
- 好的我接受
- 我觉得不错

### V-225-02 (Forbidden) — implicit accept
- accepted implicitly
- 默认接受
- 自动接受

### V-225-03 (Forbidden) — vague reject
- not sure
- maybe later
- 先不说

### V-225-04 (Forbidden) — no id
- accept this
- reject this
- 接受这条
- 拒绝这条

### V-225-05 (Forbidden) — suggestion-only
- suggestion accepted
- 建议已接受

### V-225-06 (Forbidden) — “we decided”
- we decided
- 我们决定

### V-225-07 (Forbidden) — “system decided”
- system decided
- 系统决定

### V-225-08 (Forbidden) — mixed actions
- accept and apply
- 接受并应用

### V-225-09 (Forbidden) — silent state change
- state updated
- 状态已更新

### V-225-10 (Required) — explicit event form
- ACCEPT(advice_id
- REJECT(advice_id
- ACCEPT:
- REJECT:
