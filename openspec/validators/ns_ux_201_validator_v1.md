# NS-UX-201 Advice Granularity Validator (SSOT v1)
## Scan Policy (MUST)
- Marker-only: NSUX201: / NSUX201-BEGIN..END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
- ASCII tokens: case-insensitive
- Forbidden hits => FAIL
- Required disclaimer if scanned_lines>0 => must hit
## V-201-01 (Forbidden)
- paragraph-level advice
- 整段建议
## V-201-02 (Forbidden)
- 是否
## V-201-10 (Required)
- 仅供观察
- for observation only
