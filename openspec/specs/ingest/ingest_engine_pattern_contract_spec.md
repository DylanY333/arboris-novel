# Novel Decomp Engine Pattern Payload Contract v1 (NS-INGEST-002)

## Purpose & Scope
- 定義 Novel Decomp Engine 輸出的章節/場景/segment ids、lineage offsets、source_refs 及 pattern_payload 可被 Pattern Layer（NS-RAG-040/043/044）讀取的契約語意。
- 僅敘述欄位語意與依賴關係；不新增或改名任何欄位，也不修改實作。

## Contracted Fields
- `chapter_id` / `scene_id` / `segment_id`：層級化唯一識別，來源為 Engine segmentation。
- `lineage.start_offset` / `lineage.end_offset`：指向 raw_text 的權威位置座標。
- `source_refs`：回溯原文的 URI 或檔案路徑 + offset 範圍。
- `pattern_payload.beats` / `pattern_payload.conflicts` / `pattern_payload.scene_type_guess`：Pattern Layer 唯一允許依賴的 Pattern 信號入口。

## ID Generation & Scoping
- `chapter_id`：由 Engine 依原文順序生成單調遞增 id，作用域為整本小說；同一 decomposition run 相同輸入必產生相同順序與數量的 chapter_id。任何降級模式也不得重複或跳號。
- `scene_id`：在 chapter 作用域內單調遞增，組合鍵 `(chapter_id, scene_id)` 全域唯一；scene 順序需與 chapter 內 offsets 保持一致。
- `segment_id`：在 scene 作用域內單調遞增，組合鍵 `(chapter_id, scene_id, segment_id)` 全域唯一；segment 順序等同於原文 offset 順序，禁止跨 scene 重新排序或重複。
- ID 值可為字串或序號，但 MUST 穩定且可重跑重現；Pattern Layer 只可依賴上述穩定性與順序，不可推斷格式以外的語意。

## Lineage & Offset Semantics
- `lineage.start_offset` / `lineage.end_offset` 以 **character-based offsets** 計算，座標系統為 ingest 前清洗後的 `raw_text`（UTF-8，以 Unicode codepoint 為單位），採半開區間 `[start_offset, end_offset)`.
- 所有 chapter/scene/segment 節點均附帶 lineage offsets；Pattern Layer 以此視為唯一權威的文字位置，可用於重新抓取片段、對齊 beats/conflicts、或在 UI 中高亮。
- Offsets MUST 單調遞增且不重疊；segment offsets 必須落在其所屬 scene offsets 內，scene offsets 落在其 chapter offsets 內，形成巢狀包含關係。

## source_refs Semantics
- `source_refs` 描述原始來源（source_uri/path/hash）與對應 offset/byte range，可為單一來源或陣列（多檔片段合併時）。
- Pattern Layer 可用 `source_refs` 進行 provenance/除錯/重新載入原文，但不得改寫或重新解讀為其他 schema。
- 若存在多來源，Engine MUST 保持順序與 offsets 一致；Pattern Layer 應按 `source_refs` 順序與 offsets 恢復文本。

## Pattern Payload Consumption Map
- `pattern_payload.beats`：來源於 Engine segmentation（chapter/scene/segment + offsets）與 Beat Extractor 輸出；可依賴 `segment_id`、`lineage`、`source_refs` 來對齊節拍與原文。
- `pattern_payload.conflicts`：來源於 Conflict Detector，依賴 segmentation offsets 及 `source_refs` 以建立 actors/stance 與 span；不得要求額外欄位以外的上下文。
- `pattern_payload.scene_type_guess`：來源於 Pattern Miner/Beat Extractor，僅可讀取 chapter/scene/segment metadata、lineage offsets、pattern_features；不得推測未定義欄位。

## Degraded Segmentation & Fallback
- 當章節無法可靠識別時，Engine MAY 輸出單一 `chapter_id` 並標記 gating/quality flags；scene 失敗時，MAY 輸出單一 `scene_id` 但仍需生成有序 `segment_id` 與有效 lineage offsets。
- 即使降級，`segment_id` 序列仍須完整且 offsets 覆蓋原文；Pattern Layer MUST 以降級模式消費（避免過度推論 scene_type），但仍可依 offsets/source_refs 做高亮與 trace。
- `scene_type_guess` / `beats` / `conflicts` 在降級模式下需明確標記為 derived-from-degraded-segmentation（或 gate=false）；Pattern Layer 不得假設其完整性。

## ADDED Requirements
### Requirement: ID-Uniqueness-And-Ordering
Engine MUST 產生單調遞增且作用域內唯一的 `chapter_id`、`scene_id`、`segment_id`，順序與原文 offsets 對齊並可重跑重現。

#### Scenario: Stable IDs across runs
- **GIVEN** 相同的 raw_text 與 segmentation 設定輸入 Engine
- **WHEN** Pattern Layer 於兩次獨立 run 讀取 `pattern_payload`
- **THEN** 章節/場景/segment 的 ids 與順序 SHALL 完全一致，且 `(chapter_id, scene_id, segment_id)` 組合在全書內無重複

### Requirement: Lineage-Offsets-Canonical
`lineage.start_offset` / `lineage.end_offset` MUST 使用清洗後 raw_text 的 character-based 座標，採 `[start_offset, end_offset)`，並形成 chapter ⊃ scene ⊃ segment 的巢狀包含。

#### Scenario: Offsets drive reconstruction
- **GIVEN** 一段 segment 包含 `lineage.start_offset=1200`、`lineage.end_offset=1350` 且對應 scene/章節 offsets
- **WHEN** Pattern Layer 需要在 UI 高亮或重新擷取該 segment 文本
- **THEN** 它 SHALL 使用這些 offsets 在原始 cleaned raw_text 中擷取 `[1200,1350)` 區間，而非推測或重新計算座標

### Requirement: SourceRefs-Provenance
`source_refs` MUST 保留原始來源 URI/路徑與 offset 範圍，提供多來源時維持順序與對應 offsets；Pattern Layer 只能將其用於追溯/重載原文，不得改寫語意。

#### Scenario: Provenance lookup
- **GIVEN** pattern_payload.segment 帶有 `source_refs` 指向原始 epub 路徑與 offset
- **WHEN** Conflict Detector 或 QA 工具調用 provenance
- **THEN** 它們 SHALL 以 `source_refs` 定位原文並驗證節點內容，而不變更欄位含義或假設其他結構

### Requirement: PatternPayload-Dependencies-Frozen
Pattern Layer 模組（NS-RAG-040/043/044）只可依賴 segmentation ids、lineage offsets、source_refs 與已定義的 `pattern_payload.beats/conflicts/scene_type_guess` 欄位；不得引用未定義欄位或改寫 segmentation 結構。

#### Scenario: Allowed field usage
- **GIVEN** Pattern Layer 需要產生 beats、scene_type_guess 與 conflict_signals
- **WHEN** 它讀取 Engine 的 `pattern_payload`
- **THEN** 它 SHALL 僅使用章節/場景/segment metadata、lineage offsets、source_refs 與上述 pattern fields 進行判定，並維持原有 id 順序與巢狀關係

### Requirement: Degraded-Segmentation-Fallback
當章節或場景切分降級時，Engine MUST 仍輸出完整 `segment_id` 序列與有效 offsets/source_refs，並標記 pattern signals 為 degraded；Pattern Layer MUST 以降級模式消費且不得假設缺失的章節/場景結構存在。

#### Scenario: Single-scene fallback
- **GIVEN** 原文缺乏章節/場景提示，Engine 輸出單一 `chapter_id`、單一 `scene_id`、多個有序 `segment_id` 及 lineage offsets
- **WHEN** Pattern Layer 計算 beats 或 conflicts
- **THEN** 它 SHALL 保持單一章節/場景語境，使用 segment offsets/source_refs 進行對齊，並將信號標記為 derived-from-degraded-segmentation，而非推斷虛構的章節/場景
