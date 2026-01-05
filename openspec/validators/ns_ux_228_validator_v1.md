# NS-UX-228 Validator v1 (SSOT / Marker-only)
## Advice Audit & Liability

### Scan Policy (MUST)
- Marker-only: NSUX228: / NSUX228-BEGIN..NSUX228-END
- Scan paths (ONLY): writingdesk/chat/services + backend/app/services + artifacts/evidence
- V-228-01..09 => FAIL
- V-228-10 required if scanned>0

### V-228-01 (Forbidden) — no audit
- no audit
- audit not required
- 不需要审计
- 无审计

### V-228-02 (Forbidden) — no responsibility
- not responsible
- system not responsible
- 免责
- 不负责

### V-228-03 (Forbidden) — liability shifted implicitly
- you are responsible for everything
- 作者全责

### V-228-04 (Forbidden) — hidden audit
- hidden audit
- 隐式审计

### V-228-05 (Forbidden) — “trust me”
- trust me
- 相信我

### V-228-06 (Forbidden) — unverifiable source
- unknown source
- 无来源

### V-228-07 (Forbidden) — unverifiable context
- context omitted
- 缺少上下文

### V-228-08 (Forbidden) — no trace
- no trace
- not tracked
- 不追踪

### V-228-09 (Forbidden) — liability undecidable
- liability unknown
- 责任不明

### V-228-10 (Required) — explicit audit+liability tokens
- AUDIT_LOG(advice_id
- AUDIT_LOG:
- LIABILITY=system
- LIABILITY=author
- 责任=系统
- 责任=作者
