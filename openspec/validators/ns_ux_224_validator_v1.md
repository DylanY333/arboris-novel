# NS-UX-224 Validator v1 (SSOT / Marker-only)
## Advice Scope Binding

### Scan Policy (MUST)
- Marker-only: NSUX224: / NSUX224-BEGIN..NSUX224-END
- Scan paths (ONLY): writingdesk/chat/services + backend/app/services + artifacts/evidence
- ASCII matching: case-insensitive; non-ASCII exact
- V-224-01..09 => FAIL
- V-224-10 required if scanned>0

### V-224-01 (Forbidden) — global / whole book scope
- overall
- entire story
- whole novel
- 全局
- 整体优化
- 通篇

### V-224-02 (Forbidden) — generic advice scope
- generally
- in general
- 通用建议

### V-224-03 (Forbidden) — unbounded scope
- everywhere
- across all
- 全部地方

### V-224-04 (Forbidden) — vague scope
- this part
- that section
- 这部分
- 那一段

### V-224-05 (Forbidden) — “optimize everything”
- optimize all
- improve everything
- 全面提升

### V-224-06 (Forbidden) — “make it better overall”
- better overall
- overall better
- 整体更好

### V-224-07 (Forbidden) — scope inference
- inferred scope
- 推断范围

### V-224-08 (Forbidden) — scope omitted
- scope omitted
- 未提供范围

### V-224-09 (Forbidden) — unscoped target
- target: all
- 目标：全部

### V-224-10 (Required) — explicit scope binding
- scope=paragraph
- scope=chapter
- scope=character
- scope=target
- scope_binding=
