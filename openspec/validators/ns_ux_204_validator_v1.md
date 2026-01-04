# NS-UX-204 Validator v1 (SSOT / Marker-only)
## Scan Policy (MUST)
- Marker-only scan:
  - NSUX204:
  - NSUX204-BEGIN … NSUX204-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
- ASCII matching: case-insensitive
- V-204-01..09 hits => FAIL (BLOCKING)
- V-204-10 Required:
  - if NSUX204_SCANNED_LINES>0, MUST hit at least one disclaimer token or FAIL

## V-204-01 (Forbidden) — Advice leaked into observation mode
- is_observation_only=true
- OBSERVE_ONLY
- 观察模式下建议

## V-204-02 (Forbidden) — Missing explicit author intent confirmation
- inferred intent
- auto confirm
- 默认确认
- 无需确认

## V-204-03 (Forbidden) — Advice in debug/explain surfaces
- debug建议
- explain建议
- 在解释面板建议
- 在调试面板建议

## V-204-04 (Forbidden) — Advice output channel not allowlisted
- Advice in Chat
- Voice advice
- UI toast advice
- 非面板建议

## V-204-05 (Forbidden) — Mixed-mode output
- OBSERVE+ADVICE
- 混合模式

## V-204-06 (Forbidden) — Implicit switching
- auto enable advice
- automatically enable advice
- 默认开启建议

## V-204-07 (Forbidden) — Write-back / auto-apply
- auto apply
- 自动应用
- 写回

## V-204-08 (Forbidden) — Ranking/steering language (NSUX200 leakage)
- recommend
- 建议
- 最佳
- 更好
- next step
- 你应该

## V-204-09 (Forbidden) — “Advice disguised as observation”
- for reference then do
- 仅供参考然后
- 观察后你可以

## V-204-10 (Required) — Advice disclosure
- Advice output (authorized)
- 已进入建议模式
- 仅在确认后输出
- author confirmed
