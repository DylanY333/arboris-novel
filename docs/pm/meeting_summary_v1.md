# PM Meeting Summary v1 — Module 1–12 Roundtable

> Scope: Product Management / Delivery Governance  
> Audience: PM (human or PM Chat role)  
> Date: 2025-12-22  
> Status: ACTIVE / GOVERNING

---

## 一、總體結論（PM 定調）

**一句話版：**

> 專案目前最大的風險不是「功能不足」，  
> 而是「尚未形成每天可驗收的一條主幹交付閉環」。

因此，PM 的首要任務不是推進所有模組，而是**守住一條可重現、可驗收、可回滾的主線**。

---

## 二、模組節奏裁決（與 Architect 決議對齊）

### ✅ P0 — PM 必須每日追蹤

#### Module 6 — WritingDesk / PromptEngine（主交付線）

**PM 唯一驗收條件：**

- 是否存在明確 canonical input / output
- 是否存在 smoke guard（PASS / FAIL 為黑白）
- 是否能每日重複跑完整 E2E Loop（非 demo）

**PM 明確禁止：**

- UX 美化
- Prompt 花樣擴張
- 多 workflow 分支
- 為未來預留的「可能有用」設計

---

#### Module 11 — Multi-Chat Layer（治理層）

PM 將此模組視為 **流程法規層（OS / 法律層）**。

**允許推進：**
- NS-SYS-910（Task Artifact Schema）
- NS-SYS-911（Task → CI / Guard Mapping）

**禁止事項：**
- 工具化超前
- Chat flow 擴張
- 角色數量增加
- 自動化超出規範層

**PM KPI：**
> 是否還有人能繞過流程偷偷交付？

---

### ▶ P1 — 可推進但不得影響主線

#### Module 3 — Orchestrator / RAG

- 僅作為 Module 6 的資料供應商
- 所有輸出必須 deterministic / cacheable / replayable
- 任何影響主線穩定性的改動 → 直接回退或凍結

---

### ⏸ P2 / P3 — PM 下 Freeze 指令

以下模組一律 Freeze（不進排程、不驗收、不討論功能）：

- Module 4 — StoryEngine runtime
- Module 7 — Character runtime
- Module 8 — Worldbook
- Module 9 — Debug
- Module 10 — DBQA
- Module 12 — WritingDesk UX

**允許內容僅限：**
- Spec 補齊
- 文件校正
- Reconciliation 更新

---

## 三、PM 的具體執行規範（硬規則）

1. **每個模組只認一份狀態來源**
   - `docs/module_maps/moduleX_*_reconciliation_v1.md`

2. **所有狀態修正必須經 PM Review**
   - 使用 `docs/module_maps/pm_reviews/moduleX_pm_review_v1.md`

3. **Auto-apply 必須通過證據門檻**
   - Tag 存在於 main
   - Guard 存在且在 main 上 exit=0

4. **Auto-apply 後必須立即 commit**
   - 不允許跨模組混合變更

5. **每日只追蹤一個問題**
   > 今天這條 E2E Loop 是否比昨天更穩定？

---

## 四、PM 紅線（不可違反）

PM 必須主動阻止以下行為：

- 為了進度美化狀態
- 為了士氣提前標 Done
- 為了未來鋪過多能力
- 同時推進兩條主線

**PM 的價值不在於推進速度，而在於：**
> 讓 Architect 不必回頭救火。

---

## 五、正式結論（PM 一句話版）

> 專案已具備審計與治理能力，  
> 但只有在 Module 6 的 E2E 主線穩定後，  
> 其他模組才有推進意義。

---

## 附註

- 本文件為 PM 治理文件，不定義技術實作
- 與 Architect Meeting Summary 結論一致，關注點不同
- 任何修改需開新版本（v2），不得覆寫 v1
