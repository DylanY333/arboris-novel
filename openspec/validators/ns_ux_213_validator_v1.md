# NS-UX-213 Validator v1 (SSOT / Marker-only)
## Scan Policy (MUST)
- Marker-only: NSUX213: / NSUX213-BEGIN..NSUX213-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
- Proof path: artifacts/evidence/ (reversible proof only)
- ASCII: case-insensitive
- V-213-01 hits => FAIL
- V-213-02 required if NSUX213_SCANNED_LINES>0

## V-213-01 (Forbidden) — implicit or default advice triggers
- 也许可以
- 你可能需要
- 我建议你
- 默认建议
- without request

## V-213-02 (Required) — explicit advice consent
- 给我建议
- 进入建议模式
- 请给建议
- advice enabled
