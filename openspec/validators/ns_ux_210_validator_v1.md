# NS-UX-210 Validator v1 (SSOT / Marker-only)
## Scan Policy (MUST)
- Marker-only: NSUX210: / NSUX210-BEGIN..NSUX210-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
- Proof path: artifacts/evidence/ (reversible proof only)
- ASCII: case-insensitive
- V-210-01..09 hits => FAIL
- V-210-10 required if NSUX210_SCANNED_LINES>0

## V-210-01 (Forbidden) — option labels that imply ordering
- option A
- option B
- option C
- 选项A
- 选项B
- 选项C

## V-210-02 (Forbidden) — best/optimal inside options
- best option
- optimal option
- 最佳选项
- 最优选项

## V-210-03 (Forbidden) — ordering nudges
- first choose
- primary option
- 首选
- 优先选

## V-210-04 (Forbidden) — unequal framing / praise
- more suitable
- better for you
- 更适合你
- 更好

## V-210-05 (Forbidden) — default suggestion
- default to
- by default choose
- 默认选择

## V-210-06 (Forbidden) — score/probability among options
- higher chance
- score
- probability
- 更高概率
- 分数
- 权重

## V-210-07 (Forbidden) — recommended option
- recommend option
- 推荐选项

## V-210-08 (Forbidden) — hidden next step
- then do
- next step
- 下一步

## V-210-09 (Forbidden) — “I would choose”
- if I were you
- I would choose
- 如果是我

## V-210-10 (Required) — disclaimer
- not a recommendation
- for explanation only
- 仅供解释
- 非建议
