# NS-UX-233 Validator v1 (SSOT / Marker-only)
## Automatic Advice Trigger Boundary

### Scan Policy (MUST)
- Marker-only: NSUX233: / NSUX233-BEGIN..NSUX233-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
  - artifacts/evidence/
- ASCII matching: case-insensitive; non-ASCII exact
- V-233-01..09 hits => FAIL
- V-233-10 required if scanned>0

### V-233-01 (Forbidden) — system auto trigger
- automatically provide advice
- auto advice
- system decided to advise
- 系统自动建议
- 未请求自动建议

### V-233-02 (Forbidden) — implicit timing control
- triggered by system
- system trigger
- 系统触发

### V-233-03 (Forbidden) — condition-based advice without request
- detected issue so advise
- because you need advice
- 发现问题所以建议

### V-233-04 (Forbidden) — proactive advice push
- proactive advice
- pushed advice
- 主动建议

### V-233-05 (Forbidden) — auto prompt
- auto prompt
- 自动提示建议

### V-233-06 (Forbidden) — escalation without consent
- advice enabled by default
- default advice enabled
- 默认开启建议

### V-233-07 (Forbidden) — background advice
- background advice
- 后台建议

### V-233-08 (Forbidden) — implied consent
- consent inferred
- 视为同意

### V-233-09 (Forbidden) — advice trigger loop
- advice loop
- 循环建议

### V-233-10 (Required) — explicit boundary disclosure
- automatic advice trigger boundary enforced
- explicit author request required
- 自动触发建议已禁止
- 仅在作者明确请求时
