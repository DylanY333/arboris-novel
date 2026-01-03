# NS-UX-203 Validator v1 (SSOT / Marker-only)

## Scan Policy (MUST)
- Marker-only scan:
  - NSUX203:
  - NSUX203-BEGIN … NSUX203-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
- ASCII token matching is case-insensitive
- Chinese tokens match as-is
- Any V-203-01..09 hit => FAIL (BLOCKING)
- If NSUX203_SCANNED_LINES > 0 and no V-203-10 hit => FAIL (BLOCKING)
- Token lists MUST be non-empty

---

## V-203-01 (Forbidden) — Advice persists across turns
- persist advice
- keep advice
- retain suggestion
- advice remains
- 保留建议
- 仍显示建议
- 未关闭建议

## V-203-02 (Forbidden) — Advice reused across chapters
- reuse advice
- apply to next chapter
- across chapters
- 用于下一章
- 跨章节复用

## V-203-03 (Forbidden) — Advice is memorized
- save advice
- remember suggestion
- store recommendation
- 写入偏好
- 长期记忆建议

## V-203-04 (Forbidden) — Advice referenced in explain/debug
- explain this advice
- audit suggestion
- based on advice
- 建议原因
- 解释该建议

## V-203-05 (Forbidden) — Advice updates live
- update advice
- live advice
- dynamic suggestion
- 实时建议
- 随编辑变化

## V-203-06 (Forbidden) — Advice pinned or minimized
- pinned advice
- always visible
- minimized advice
- 常驻建议
- 折叠建议

## V-203-07 (Forbidden) — Advice reappears automatically
- auto show advice
- show again
- reappear
- 自动出现
- 再次显示

## V-203-08 (Forbidden) — Advice returns after rejection
- alternative advice
- try another suggestion
- still consider
- 换个建议
- 仍可考虑

## V-203-09 (Forbidden) — Psychological residue hints
- keep in mind
- still watching
- we’ll revisit
- 仍在关注
- 稍后再说

## V-203-10 (Required) — Explicit exit declaration
- advice closed
- suggestion dismissed
- exit advice
- 建议已关闭
- 已结束建议
- 不再显示建议
