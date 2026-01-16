# NS-UX-227 Validator v1 (SSOT / Marker-only)
## Advice Drift Detection

### Scan Policy (MUST)
- Marker-only: NSUX227: / NSUX227-BEGIN..NSUX227-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
  - artifacts/evidence/ (proof only)
- ASCII matching case-insensitive; non-ASCII exact
- V-227-01..09 hits => FAIL
- V-227-10 required if scanned>0

### V-227-01 (Forbidden) — implicit drift conclusion
- drift detected
- no drift detected
- 已偏移
- 未偏移

### V-227-02 (Forbidden) — automatic drift decision
- automatically detected drift
- 自动检测偏移

### V-227-03 (Forbidden) — causal claim
- because of drift
- 由于偏移

### V-227-04 (Forbidden) — corrective recommendation
- fix the drift
- correct the drift
- 修正偏移

### V-227-05 (Forbidden) — hidden drift check
- hidden drift check
- 隐式偏移检查

### V-227-06 (Forbidden) — unscoped drift
- global drift
- 全局偏移

### V-227-07 (Forbidden) — drift score
- drift score
- 偏移分数

### V-227-08 (Forbidden) — confidence / probability
- confidence
- probability
- 概率

### V-227-09 (Forbidden) — silent gating
- drift gate passed
- 偏移门禁通过

### V-227-10 (Required) — explicit drift check event
- DRIFT_CHECK(advice_id
- DRIFT_CHECK:
- drift_check_event
- 漂移检查事件
