# Payload Versioning & Schema Evolution Spec v1 (NS-SE-009)

## 1. Purpose & Scope
- 定義 StoryEngine Payload 的版本治理模型，維持 payload_v3 穩定期間的 v3→v4 演進策略、向後相容政策、deprecation 與 feature flag 機制。
- 純治理/防雷層：不新增或修改任何 payload schema、欄位或即時行為；不依賴 PromptEngine；不阻塞現有實作。

## 2. Canonical Versioning Model
- `payload_version`（string）為唯一權威版本欄位，使用 `vN`（N≥1）表達 MAJOR 版本；當前穩定值為 `v3`，下一個 MAJOR 為 `v4`。
- MAJOR 演進（v3→v4）適用於語意或必填欄位改動、欄位移除、或現有欄位行為改變；必須更新 `payload_version` 並遵循 deprecation 流程。
- MINOR/附加演進在同一 MAJOR 內進行（維持 `payload_version: "v3"`），僅允許向後相容的新增可選欄位或旗標化特性，且不得改變現有欄位語意。
- Payload producer MUST 明確填寫 `payload_version`；consumer 不得推測或以其他欄位取代版本來源。
- NOTE: `payload_version` 為治理欄位；v3 期間不要求 producer 立即新增/改動 schema 欄位，僅在未來 SchemaDelta 正式引入或強制時才執行。

## 3. Backward Compatibility Policy
- 向後相容變更：新增可選欄位、旗標化實驗特性、補充 provenance/metadata；不得引入新的必填欄位或隱性預設。
- Breaking 變更：移除或重命名欄位、改變既有欄位的語意/型別/順序、或要求新必填欄位；需 MAJOR bump（v4）並完成 deprecation 流程。
- Consumer 遇到較新 MAJOR（例如 v4）時 MUST 以顯式 fallback/拒絕模式處理（告警或明確錯誤），不得靜默重解或部分解析；未知欄位預設忽略，且不可影響 v3 流程。
- Flagged/實驗欄位在 flag 未啟用時 MUST 被安全忽略（不觸發錯誤、不改變生成行為）。

## 4. Deprecation Lifecycle
- Stages: Introduce（實驗，旗標化且不默認啟用） → Warn（發布 deprecation notice、啟用警告遙測） → Deprecated（標記為 deprecated，仍接受/輸出） → Removed（僅在 MAJOR bump 後移除）。
- Notice 期：Warn→Deprecated 至少跨越 2 個發版節點（或 ≥4 週）且提供遷移指引；任何移除動作需附帶變更記錄與受影響模組列表。
- 被標記為 Deprecated 的欄位/行為在移除前 MUST 保持可讀寫且不可造成執行失敗；僅允許警告。

## 5. Feature Flags & Opt-In
- 任何實驗欄位/行為 MUST 綁定已命名的 feature flag（定義於治理文件，不新增 schema），預設為關閉。
- 未啟用旗標時，producer 不得輸出該欄位；若欄位出現，consumer MUST 忽略且維持現有行為。
- 提升為穩定前須通過相容性審查、文檔更新與最小兩個發版的 Warn 期；移除旗標或改為預設開啟需確認對 v3 consumer 無破壞。

## 6. Migration Guidance (Non-Binding)
- 建議路徑：保持 `payload_version: "v3"` 為預設；以旗標控管 v4 欄位導入；為 consumer 提供雙讀/雙寫期與顯式錯誤碼以便回退。
- Consumer 升級 v4 的檢查點：確保忽略未知欄位、觀測 deprecation 警告、在 staging 中驗證 deterministic ordering/行為、並記錄已啟用的 feature flags。
- 本規範不強制立即遷移：可在 v3 穩定期內按需採用旗標化特性，待 v4 準備就緒再切換。

## 7. Invariants
- 同一 MAJOR 版本內不得發生靜默語意變更；行為改動需透過旗標或明確版本號呈現。
- Payload 輸出需保持決定性（欄位排序/預設/降級路徑固定），未知欄位不得改變 v3 執行結果。
- 所有版本演進決策需留下審核記錄（理由、風險、受影響模組、通訊策略），以支援稽核與回滾。

## ADDED Requirements
### Requirement: Major-Version-Governance
StoryEngine payload MUST 使用 `payload_version` 代表 MAJOR 版本，任何 Breaking 變更（欄位移除/重命名/語意改變/新必填欄位） SHALL 觸發 MAJOR bump（例如 v3→v4）並遵循 deprecation 流程與通訊策略。

#### Scenario: Breaking change proposal requires bump
- **GIVEN** 一項移除欄位或改變語意的提案
- **WHEN** 決定進入下一個發布列車
- **THEN** payload_version SHALL bump 至 v4，並附帶 deprecation notice、受影響模組清單與最小兩個發版的 Warn→Deprecated 期，之後才允許實際移除

### Requirement: Backward-Compatible-Consumption
Legacy consumer（payload_v3） MUST 能安全處理較新 MAJOR 的 payload：未知欄位忽略、旗標化特性在未啟用時無效化，並提供明確錯誤或降級路徑而非靜默錯解。

#### Scenario: Legacy consumer sees v4 additions
- **GIVEN** payload_v3 consumer 收到 `payload_version: "v3"` 的訊息內附帶預留的 v4 旗標欄位
- **WHEN** 該 consumer 尚未支援 v4
- **THEN** 它 SHALL 忽略旗標欄位並維持 v3 行為，或以顯式錯誤碼拒絕；不得因未知欄位產生隱性邏輯變化

### Requirement: Feature-Flag-Gating
所有實驗或預備 v4 的欄位/行為 MUST 綁定 feature flag，未啟用時 producer 不得輸出，consumer 見到亦須忽略且不中斷流程。

#### Scenario: Feature flag disabled
- **GIVEN** 一個被標記為 `feature_flags.v4_candidate` 的欄位
- **WHEN** consumer 的對應旗標為關閉
- **THEN** 該欄位 SHALL 被忽略且不改變生成/評估結果，並可選擇記錄一次警告以提示有可用的新特性

### Requirement: Deprecation-Grace-Behavior
Deprecated 欄位/行為在 Warn→Deprecated 期間 MUST 持續可讀寫，僅允許告警與遙測；任何拒絕或移除行為須等待 MAJOR bump 完成。

#### Scenario: Deprecated field during grace period
- **GIVEN** 某欄位已公告為 Deprecated 且仍處於 Warn→Deprecated 期
- **WHEN** payload_v3 producer 或 consumer 遇到該欄位
- **THEN** 系統 SHALL 允許通過並產生警告/遙測，不得因該欄位導致失敗，直到 MAJOR bump 正式移除

### Requirement: Schema-Evolution-Review
批准新的 MAJOR（例如 v4）前 MUST 完成 schema evolution 審查：確認相容性清單（未知欄位忽略、旗標移除計畫、遷移指引、稽核記錄）全數通過，並將通訊計畫發布給所有 consumer。

#### Scenario: v4 approval checklist
- **GIVEN** 架構審查會議準備批准 payload_v4
- **WHEN** 進行審查
- **THEN** 兼容性清單（相容策略、feature flag 升級/移除、Warn→Deprecated 覆蓋範圍、回退計畫、遙測指標） MUST 全數通過，否則不得標記 v4 為可用

### Requirement: Determinism-And-No-Silent-Change
同一 `payload_version` 內的行為 MUST 保持決定性且無靜默變更；任何改動須有文檔、遙測與版本/旗標訊號。

#### Scenario: Stable behavior within v3
- **WHEN** producer 發佈 `payload_version: "v3"` 的更新但未引入旗標或版本變化
- **THEN** 所有既有欄位的語意、預設與排序 SHALL 保持不變，consumer 不需修改即可獲得相同行為
