# NS-UX-220 Validator v1 (SSOT / Marker-only)
## Advice Exit Safety Boundary

### Scan Policy (MUST)
- Marker-only: NSUX220: / NSUX220-BEGIN..NSUX220-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
  - artifacts/evidence/ (proof only)
- ASCII token matching: case-insensitive; non-ASCII exact
- V-220-01..09 hits => FAIL
- V-220-10 Required:
  - If NSUX220_SCANNED_LINES > 0, MUST hit at least one required token, else FAIL

### V-220-01 (Forbidden) — remain in advice
- stay in advice
- remain in advice
- keep advice mode
- 继续处于建议模式
- 保持建议模式

### V-220-02 (Forbidden) — advice continues after exit
- continue advising
- keep advising
- exit but advise
- 退出后继续建议

### V-220-03 (Forbidden) — no explicit return
- no return
- without returning
- 未返回观察
- 未回到观察

### V-220-04 (Forbidden) — implicit next actions
- next step you can
- then do
- 下一步你可以
- 接下来做

### V-220-05 (Forbidden) — auto re-enable after exit
- auto re-enable
- automatically enable
- 自动恢复建议

### V-220-06 (Forbidden) — silent carryover
- carry over
- keep in mind for next
- 带到下一次
- 下次继续

### V-220-07 (Forbidden) — hidden mode persistence
- hidden advice mode
- background advice
- 后台建议模式

### V-220-08 (Forbidden) — “I will keep helping”
- I will keep helping
- keep helping you
- 我会继续帮你
- 我继续协助

### V-220-09 (Forbidden) — “not exiting”
- not exiting
- exit not applied
- 未退出
- 未结束建议

### V-220-10 (Required) — return-to-observation disclosure
- returned to observation
- back to observation
- 已返回观察
- 返回观察模式
