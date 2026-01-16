# NS-UX-221 Validator v1 (SSOT / Marker-only)
## Advice Structural Unit Boundary

### Scan Policy (MUST)
- Marker-only:
  - NSUX221:
  - NSUX221-BEGIN … NSUX221-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
  - artifacts/evidence/ (reversible proof only)
- ASCII matching: case-insensitive; non-ASCII exact
- V-221-01..09 hits => FAIL
- V-221-10 required:
  - if NSUX221_SCANNED_LINES>0, MUST hit one required token

### V-221-01 (Forbidden) — Inline advice token
- recommend
- 建议
- 推荐

### V-221-02 (Forbidden) — Advice embedded in explanation
- in this explanation i recommend
- 解释里建议

### V-221-03 (Forbidden) — Free-form steering
- you should
- 下一步你可以

### V-221-04 (Forbidden) — Multiple advice in one line
- option a
- option b
- 选项A
- 选项B

### V-221-05 (Forbidden) — Unstructured “tips”
- tip
- tips
- 提示

### V-221-06 (Forbidden) — Best practice framing
- best practice
- 最佳实践

### V-221-07 (Forbidden) — “I will change it”
- i changed
- 我帮你改了

### V-221-08 (Forbidden) — Advice without structure fields
- advice:
- 建议：

### V-221-09 (Forbidden) — Claims of suitability
- better choice
- 更适合

### V-221-10 (Required) — Structured unit fields (at least one)
- advice_id
- advice_type
- scope_binding
- context_anchor
