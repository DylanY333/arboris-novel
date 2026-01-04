# NS-UX-200 Language Boundary Validator (SSOT v1)
## Scan Policy (MUST)
- Marker-only: NSUX200: / NSUX200-BEGIN..END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
- ASCII tokens: case-insensitive
- Any forbidden hit => FAIL (BLOCKING)
## V-200-01 (Forbidden)
- 建议
- 推荐
- suggestion
- recommendation
## V-200-02 (Forbidden)
- 更好
- 最佳
- best
- optimal
## V-200-03 (Forbidden)
- 下一步
- 试着
- you should
## V-200-04 (Required disclaimer if scanned_lines>0)
- 仅供观察
- for explanation only
