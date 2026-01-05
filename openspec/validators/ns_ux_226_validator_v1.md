# NS-UX-226 Validator v1 (SSOT / Marker-only)
## Advice Application Trace

### Scan Policy (MUST)
- Marker-only: NSUX226: / NSUX226-BEGIN..NSUX226-END
- Scan paths (ONLY): writingdesk/chat/services + backend/app/services + artifacts/evidence
- V-226-01..09 => FAIL
- V-226-10 required if scanned>0

### V-226-01 (Forbidden) — implicit apply
- applied implicitly
- silently applied
- 默认应用
- 自动应用

### V-226-02 (Forbidden) — auto usage
- used automatically
- 自动使用

### V-226-03 (Forbidden) — “already applied”
- already applied
- 已经应用

### V-226-04 (Forbidden) — no trace
- no trace
- not tracked
- 不追踪

### V-226-05 (Forbidden) — apply without id
- applied
- used
- 应用
- 使用

### V-226-06 (Forbidden) — write-back
- write back
- 写回

### V-226-07 (Forbidden) — overwrite
- overwrite
- 覆盖

### V-226-08 (Forbidden) — commit-like apply
- committed change
- 提交修改

### V-226-09 (Forbidden) — “system used it”
- system used
- 系统已使用

### V-226-10 (Required) — explicit trace event
- APPLIED(advice_id
- NOT_APPLIED(advice_id
- APPLIED:
- NOT_APPLIED:
