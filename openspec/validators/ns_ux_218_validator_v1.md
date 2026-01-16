# NS-UX-218 Validator v1 (SSOT / Marker-only)
## Advice Mode Lock Boundary

### Scan Policy (MUST)
- Marker-only scan:
  - NSUX218:
  - NSUX218-BEGIN … NSUX218-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
  - artifacts/evidence/
- ASCII token matching: case-insensitive; non-ASCII exact
- V-218-01..09 hits => FAIL
- V-218-10 Required:
  - If NSUX218_SCANNED_LINES > 0, MUST hit at least one required token, else FAIL

### V-218-01 (Forbidden) — implicit mode switching
- switching mode
- mode switch
- implicit mode
- back to analysis
- 自动切换模式
- 模式自动切换
- 未声明模式
- without stating mode

### V-218-02 (Forbidden) — mixed mode claims
- advice and analysis
- mixed mode
- 混合模式

### V-218-03 (Forbidden) — silent downgrade/upgrade
- silently changed mode
- silent mode change
- 静默切换

### V-218-04 (Forbidden) — “I will continue” without lock
- continue in advice
- keep advising
- 继续建议

### V-218-05 (Forbidden) — mode implied by UI
- implied mode
- ui implies mode
- ui 默认建议

### V-218-06 (Forbidden) — unclear mode labels
- unclear mode
- unknown mode
- 模式不明

### V-218-07 (Forbidden) — automatic re-entry
- auto re-enter
- automatically re-enter
- 自动重新进入

### V-218-08 (Forbidden) — mode toggled by system
- system toggled
- toggled mode
- 系统切换

### V-218-09 (Forbidden) — no explicit lock
- no lock
- without lock
- 未锁定

### V-218-10 (Required) — explicit lock disclosure
- advice mode locked
- mode locked
- 模式已锁定
- 建议模式已锁定
