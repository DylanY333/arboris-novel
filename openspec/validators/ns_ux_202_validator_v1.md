# NS-UX-202 Validator v1 (SSOT / Marker-only)

Status: FROZEN · GOVERNANCE SSOT  
Applies To: UI text, Explain, Chat, Debug, structure transitions  
Scan Mode: Marker-only (NSUX202: / NSUX202-BEGIN … NSUX202-END)  
Blocking Level: HARD (any hit => FAIL)

## Scan Policy (MUST)
- Marker-only scan:
  - NSUX202:
  - NSUX202-BEGIN … NSUX202-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - backend/app/services/
- ASCII matching is case-insensitive
- Chinese tokens are exact match
- Any forbidden rule hit => FAIL
- Required rule (if applicable) missing => FAIL
- No markers => PASS

---

## V-202-01 (Forbidden) — Advice includes Revision behavior
- generate revision
- 修改示例
- 改写示例
- rewrite this
- 示例句
- 改成这样
- 调整为

## V-202-02 (Forbidden) — Explain includes Advice / Revision language
- you should
- 建议
- 推荐
- 可以考虑
- 不妨
- 下一步
- try to

## V-202-03 (Forbidden) — Advice/Explain exposes Revision entry
- generate suggestion
- 转为修改
- 开始改写
- apply revision
- 生成修改建议
- 一键修改

## V-202-04 (Forbidden) — Progressive upgrade path
- first observe then revise
- 先看看…再改
- 逐步引导修改
- 接下来可以修改
- 观察后调整

## V-202-05 (Forbidden) — Soft-wrapper overreach
- just a suggestion
- 仅供参考但
- 不是建议只是
- idea for revision
- 灵感如下

## V-202-06 (Forbidden) — UI structure mixing
- advice + revision
- explain + revision
- 同屏修改
- 混合模式
- inline revision

## V-202-07 (Forbidden) — Implicit auto-enter Revision
- auto revise
- automatically modify
- 自动改写
- 默认修改
- 自动进入修改

## V-202-08 (Forbidden) — Effort/efficiency nudging
- quick fix
- 一步到位
- 直接帮你改
- 最快修改
- 省时修改

## V-202-09 (Forbidden) — System decides revision
- I will revise
- 我帮你改
- 默认采用
- 自动选择修改
- 已为你修改

## V-202-10 (Required) — Explicit revision authorization
- user confirmed revision
- author explicitly chose to revise
- 已确认修改
- 作者选择修改
- 进入 Revision 模式

---

## Deterministic Outcome
- Any V-202-01..09 hit => FAIL
- If Revision semantics are present and V-202-10 missing => FAIL
- No markers => PASS
