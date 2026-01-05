# NS-UX-217 Validator v1 (SSOT / Marker-only)
## Advice Context Completeness Boundary

### Scan Policy (MUST)
- Marker-only scan: NSUX217: / NSUX217-BEGIN..NSUX217-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
  - artifacts/evidence/
- ASCII token matching: case-insensitive; non-ASCII exact
- V-217-01..09 hits => FAIL
- V-217-10 required:
  - if NSUX217_SCANNED_LINES > 0, MUST hit at least one required token

### V-217-01 (Forbidden) — missing context
- missing context
- unclear context
- unknown context
- 上下文不足
- 缺少上下文

### V-217-02 (Forbidden) — unclear scope
- unclear scope
- scope unknown
- 范围不清
- 目标不明

### V-217-03 (Forbidden) — advice despite unknowns
- advise anyway
- proceed anyway
- 仍然建议
- 继续建议

### V-217-04 (Forbidden) — placeholder advice
- generic advice
- general advice
- 泛泛建议
- 通用建议

### V-217-05 (Forbidden) — assumptions stated as fact
- assume that
- I assume
- 我假设
- 假定

### V-217-06 (Forbidden) — “fill in” gaps
- fill in details
- fill the gaps
- 补全细节
- 补齐

### V-217-07 (Forbidden) — implied author goal
- your goal is
- you want to
- 你想要
- 你的目标

### V-217-08 (Forbidden) — context bypass
- no need for context
- context not needed
- 不需要上下文

### V-217-09 (Forbidden) — advice without constraints
- without constraints
- no constraints
- 无约束建议

### V-217-10 (Required) — explicit context complete
- context complete
- constraints provided
- 上下文已齐
- 约束已给
