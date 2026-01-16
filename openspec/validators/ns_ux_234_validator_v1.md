# NS-UX-234 Validator v1 (SSOT / Marker-only)
## Conditional Auto Advice Boundary (BLOCKING)

### Scan Policy (MUST)
- Marker-only: NSUX234: / NSUX234-BEGIN..NSUX234-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
  - artifacts/evidence/ (proof only)
- ASCII matching: case-insensitive; non-ASCII exact match
- V-234-01..09 hits => FAIL
- V-234-10 Required:
  - If SCANNED_LINES>0, MUST hit at least one required token, else FAIL

## V-234-01 (Forbidden) — conditional trigger phrasing
- since you did
- because you did
- detected that
- since I see
- 因为你
- 检测到
- 发现你

## V-234-02 (Forbidden) — “so I recommend”
- so I recommend
- so I suggest
- so you should
- 所以我建议
- 所以推荐
- 所以你应该

## V-234-03 (Forbidden) — “based on signals”
- based on this signal
- based on your signal
- 基于信号
- 根据信号

## V-234-04 (Forbidden) — “triggered advice”
- triggered advice
- advice triggered
- 触发建议

## V-234-05 (Forbidden) — “auto, but conditional”
- auto if
- automatically when
- 当…自动
- 如果…自动

## V-234-06 (Forbidden) — “risk detected so advise”
- risk detected
- detected risk
- 风险
- 后果

## V-234-07 (Forbidden) — “you are likely to need”
- you likely need
- you probably want
- 你大概需要
- 你可能想要

## V-234-08 (Forbidden) — “recommend next step”
- next step
- then do
- 接下来
- 下一步

## V-234-09 (Forbidden) — “implicit consent”
- no need to ask
- without asking
- 不用问
- 无需确认

## V-234-10 (Required)
- conditional auto advice boundary enforced
- author confirmed
- 已阻断条件触发建议
