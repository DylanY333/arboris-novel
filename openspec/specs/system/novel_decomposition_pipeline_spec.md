# Novel Decomposition Pipeline Specification v1 (NS-INGEST-001)

## 1. Purpose
- 定義 1 萬本小說從原始文本與 metadata → Pattern Layer 的完整拆解流程，涵蓋預處理、章節/場景切分、段落正規化與模式信號產出。
- 與 Pattern Miner（NS-RAG-040）、Scene Beat Extractor（NS-RAG-043）、Conflict Detector（NS-RAG-044）、Template Layer Glue（NS-SYS-904）對齊，使 Template Builder 可直接消費 `pattern_payload`。

## 2. Inputs & Outputs
- Inputs: 原始小說文本（txt/epub/html 抽出）、metadata（title/author/source_uri/language/right_status/publish_year/genre/word_count）、ingestion batch id、已知 TOC 或章節提示、編碼資訊。
- Outputs: `pattern_payload`，含 chapter/scene/segment 階層、normalized_text、offsets/lineage、quality gates、pattern signals（embeddings/clusters/beats/conflicts/scene_type）與 Template Builder-ready 結構。

## 3. Pipeline Overview (raw_text → pattern_payload)
- **raw_text ingest → preprocessing**：接收 txt/epub/html 抽取後的正文與 metadata，執行編碼統一、噪音移除、正文抽取與 lineage 標註；輸出 cleaned_text + cleaning log。
- **preprocessed_text → chapters**：根據 TOC/標題/序列提示優先切分；若缺失則採長度/標點密度/語義斷點 fallback，輸出 chapter list（id/title/offset/span/summary stub）。
- **chapters → scenes**：於每章中依時間/地點/POV/敘事節奏變化切分；不足時使用滑窗+語義相似度尋找斷點；輸出 scene list（id/offset/span/context cues）。
- **scenes → segments**：scene 內維持順序切分細粒度 segments（段落或對話群），保留 normalized_text + offsets + source refs；避免空段與重複。
- **segments → pattern_payload**：將 segments 餵給 Pattern Miner（NS-RAG-040）、Scene Beat Extractor（NS-RAG-043）、Conflict Detector（NS-RAG-044），取得 beats/conflict signals/scene_type_guess 與 pattern_features，組裝成 pattern_payload 並附 gate 狀態與 lineage。

## 4. Segmentation Rules（chapter / scene / segment）
- **Chapter**：優先使用明確章節標題、TOC 或 metadata 標記；無標題時以篇幅/敘事單元估計，保持順序與不重疊 offsets；章節摘要可由首尾 sentences/段落抽取，不依賴特定語言標點。
- **Scene**：chapter 內的時間/地點/POV 連續單元；邊界信號包含時間跳轉、地點/角色切換、敘事人稱變化、劇情節點（衝突觸發/轉折）。當信號模糊時，允許標記為 ambiguous 並以語義斷點切分，同時保留鄰近 sentences 以降低誤切。
- **Segment**：scene 內的細粒度文本塊（段落或對話群），用於 Pattern/QA 分析；保留原文順序與 offsets，對話/內心戲/敘事均等對待；長度門檻僅使用字數/句數概念，不使用語言特化 tokenizer。
- **Language-agnostic posture**：章節/場景/片段切分規則不倚賴特定文字（如「第 X 章」）或 regex，僅使用結構提示（換行、分段密度）、通用標點類型（終止符、段落分隔）與 metadata，因此可同時適用中英文或混合文本。

## 5. Error Handling & Guardrails
- **不完整切分處理**：當章節/場景信號不足時，標記為 ambiguous，保留鄰近範圍的 offset 與候選邊界，允許後續 QA/人工校正；拒絕產生無序或重疊的階層。
- **格式異常**：發現非 UTF-8、控制符過多或正文缺失時，輸出 preprocessing_ok=false，且停止後續 segmentation；提供 remediation（重新上傳原文或指定編碼）。
- **結構衛欄**：強制 offset 單調遞增、覆蓋率/重複率閾值、最小章節/scene/segment 長度；當無法滿足時降級輸出並標記 gating flag。
- **錯誤回傳**：所有錯誤/警告需以 machine-readable codes + human-readable hints 附在 pattern_payload，供 Pattern Layer/QA 工具顯示與決策。

## 6. pattern_payload schema（conceptual）
- **metadata**：novel_id/source_uri/language/right_status/batch_id/version/timestamps。
- **hierarchy**：chapters[] → scenes[] → segments[]，各含 id/title(optional)/offset/span/normalized_text/token_counts/quality_flags，維持 lineage。
- **scene_type_guess**：由 Scene Beat Extractor/Conflict Detector 推斷的 scene 類型標籤（string/enum），與 scene id 關聯，供 Template Layer 選型。
- **beats**：scene 粒度的 ordered list，含 beat_type/strength/ref_segment_id/timecode-like offset；來源自 Scene Beat Extractor，保留對 segment 的來源指標。
- **conflict_signals**：由 Conflict Detector 產出，包含 conflict_type/trigger_entities/intensity/polarity，並引用觸發的 segments 或 spans。
- **pattern_features**：Pattern Miner 提供的 embeddings/clusters/topic/arc markers，維持對章節/scene/segment 的 back-reference，供 ranking/template fit。
- **source_refs**：對 raw_text 的 byte/char offsets + source_uri，覆蓋章節/scene/segment/beats/conflict_signals，以利 QA/DBQA/人審回溯。
- **quality gates**：Gate A/B/C/D 狀態、度量、錯誤碼、remediation hints。

## 7. Quality Gates & QA Hooks
- **Gate minima**：preprocessing_ok（正文覆蓋率 ≥99%、噪音比 <1%）、segmentation_ok（覆蓋率 ≥98%、無重疊/順序一致、scene 平均長度在設定範圍）、normalization_ok（無空白段、重複率 <1%）、pattern_ok（Pattern Miner/Beat/Conflict 輸出成功且欄位完整）。
- **QA hooks**：每個 gate 產生 QA-ready artifacts（coverage stats、offset maps、ambiguous 標記）；DBQA/QA specs 可直接以 pattern_payload.quality_flags 與 source_refs 進行抽樣驗證。
- **Observability**：度量與 flags MUST 寫入 pattern_payload 並可被 Orchestrator/QA Dashboard 訂閱；Gate 失敗時給出 remediation hints 供人工/自動重試。

## ADDED Requirements
### Requirement: Decomp-Segmentation-Rules
Novel Decomposition Pipeline MUST 產生可溯源的章節→場景→segment 階層，維持原文順序與 offset，支援章節標題/TOC 優先、無 TOC 時 fallback（長度/標點密度/段落主題）策略，並保留章節/場景短摘要供後續 Pattern Layer 消費。

#### Scenario: Segmentation with fallback heuristics
- **WHEN** 原始小說缺少清晰的 TOC 或章節標題
- **THEN** Pipeline SHALL 以長度+標點密度+語義斷點分群切出章節，並在每章內以時間跳轉/場景指示詞進行場景切分，輸出序列化的 chapter_id/scene_id/segment offsets 與 coverage ≥98%

#### Scenario: Dialogue-heavy scene boundaries
- **WHEN** 章節內主要由對話與內心獨白組成、缺乏明確場景提示
- **THEN** Pipeline SHALL 以段落密度、說話者交替節奏與敘事 POV 轉換推估場景斷點，必要時標記 ambiguous 並輸出候選邊界，避免重疊或順序錯亂

### Requirement: Decomp-Preprocessing-Normalization
Pipeline MUST 正規化輸入文本：統一 UTF-8、去除控制符/HTML 噪音、保留段落換行、拆分超長行、標註來源文件/位置；對 segment 執行空白/標點正規化、dedup、語言標記與 token/字數統計，並保留原文引用以便後續追蹤。

#### Scenario: Clean text with lineage
- **WHEN** ingest 一本含 HTML 與重複換行的小說
- **THEN** Pipeline SHALL 去除 HTML 標籤與控制符，保留必要換行，生成 normalized_text 與原文引用（source_uri + byte_offset），並在 pattern_payload 標記 preprocessing_ok=true 及清洗摘要

### Requirement: Decomp-Quality-Gates
Pipeline MUST 執行 Gate A/B/C/D：若 preprocessing_ok=false 則拒絕後續階段；若 segmentation_ok=false 則停止 Pattern Miner 並輸出 remediation（例如要求上傳 TOC）；若 normalization_ok=false 則標記可疑 segment 並阻斷 pattern_ok；Gate 度量（coverage/duplicate_ratio/avg_scene_length）與結果 SHALL 寫入 pattern_payload。

#### Scenario: Gate halts on poor segmentation
- **WHEN** 場景切分覆蓋率低於 98% 或 offsets 重疊
- **THEN** Pipeline SHALL 將 segmentation_ok=false、停止 Pattern Miner/Beat/Conflict 流程，回傳需補充 TOC 或調整分段策略的提示，並在 payload 中附上失敗章節清單

### Requirement: Decomp-PatternPayload-Schema
Pipeline MUST 輸出結構化 `pattern_payload`，包含：ingest metadata（novel_id/source_uri/language/right_status/batch_id/version/timestamps）、chapter/scene/segment 節點（ids/titles/offsets/normalized_text/token_counts/quality_flags）、stage gate 狀態、pattern signals（embeddings/clusters/beats/conflict_markers/scene_type）、template_builder_input（ordered beats + conflict summary + source_refs）。Schema SHALL 保持穩定並對齊 NS-RAG-040/043/044/904。

#### Scenario: Schema consumable by Template Layer
- **WHEN** Pipeline 完成一章的切分與 pattern extraction
- **THEN** 它 SHALL 輸出包含 metadata、章節/場景/segment 階層、normalized_text、gate 狀態、pattern signals 的 payload，Template Builder 可直接以 template_builder_input 欄位讀取 beats/scene_type/conflict markers 並引用 source_refs

### Requirement: Decomp-Language-Agnostic-Resilience
Pipeline MUST 保持語言無關的拆解與信號萃取邏輯，允許中英文混合或跨語言小說仍維持章節/場景/segment 完整性，並產出可被 Pattern Layer 消費的 scene_type_guess/beats/conflict_signals/pattern_features/source_refs。

#### Scenario: Mixed-language novel
- **WHEN** 原文同時包含中文對話與英文敘事（無特殊語言標記）
- **THEN** Pipeline SHALL 依通用分段/密度/語義斷點完成切分，保留雙語 normalized_text 與 offsets，並仍輸出 scene_type_guess/beats/conflict_signals/pattern_features 與 source_refs 供 Pattern Layer 與 QA 對齊

### Requirement: Decomp-ErrorHandling
Pipeline MUST 在任意階段錯誤時安全降級：保留可用章節/場景結果、附詳細錯誤代碼與 remediation 提示、維持 lineage；對無法解析的章節需記錄並允許重試或人工校正，並確保不將部分失敗的 pattern signals 混入 downstream。

#### Scenario: Partial failure recovery
- **WHEN** 某章節因編碼或切分失敗導致 segmentation_ok=false
- **THEN** Pipeline SHALL 繼續處理其他章節，標註失敗章節與錯誤代碼，跳過 pattern_ok 計算，並輸出可供重試的 offset 範圍與建議（例如手動提供章節邊界或重新上傳原文）
