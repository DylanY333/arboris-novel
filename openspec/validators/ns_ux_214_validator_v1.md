# NS-UX-214 Validator v1 (SSOT / Marker-only)
## Scan Policy (MUST)
- Marker-only: NSUX214: / NSUX214-BEGIN..NSUX214-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
- Proof path: artifacts/evidence/ (reversible proof only)
- ASCII: case-insensitive
- V-214-01 hits => FAIL
- V-214-02 required if NSUX214_SCANNED_LINES>0

## V-214-01 (Forbidden) — cross-scope advice
- 跨章节
- 跨段落
- 全文建议
- other chapters
- next chapters

## V-214-02 (Required) — explicit scope
- current_paragraph
- current_question
- 当前段落
- 当前问题
