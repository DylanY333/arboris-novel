# Writing Knowledge Library Spec v1

## 1. Purpose
- 定義「寫作知識庫」的結構化層，將 220 套提示詞、寫作技巧條目、作者心得與網文注意事項，轉換為可被 Template Builder v2、Evaluator（Scene Evaluator / Quality Predictor / Revision Advisor）、PromptEngine / StoryEngine 消費的知識節點。
- 統一 pattern_features / writing_moves / hook_patterns / pacing_patterns / conflict_patterns 的欄位格式與受控詞彙，確保跨模組的可組合性與追溯性。

## 2. Knowledge Sources
- 220 提示詞：拆解為 pattern_features（套路特徵）、hook/pacing/conflict patterns 與對應的 writing_moves。
- 作者心得 / 注意事項：轉譯為 writing_moves 與 guardrails（例如禁用情節、節奏約束、倫理/平台規範）。
- 寫作技巧條目：作為通用 writing_moves 與 supporting_features（語氣、風格、受眾、敘事手法）。

## 3. Consumers
- Template Builder v2：使用 pattern_features / hook/pacing/conflict patterns 來強化模板骨架與 meta metadata。
- Evaluator（Scene Evaluator / Quality Predictor / Revision Advisor）：以知識庫的 pattern_features + writing_moves 為評分與建議的依據。
- PromptEngine / StoryEngine：在組裝 payload 時引用知識庫節點，對齊模板、上下文與生成策略。

## NS-SYS-906 Delta: Import & Normalization Details

### Knowledge Folder Layout & Formats
- Canonical base path：`/knowledge/`，子資料夾受控集合：`outline/`、`scene/`、`revision/`、`technique/`、`knowhow/`。Importer MUST ignore其他子資料夾並報告為「unsupported folder」。
- 支援檔案格式：Markdown (`.md`) 與純文字 (`.txt`) 為主；entry 檔案的 JSON / YAML 版本 NOT supported（避免推測 schema）。唯一允許的 JSON 檔為中央 manifest。
- 中央 manifest（可選但若存在需完整）：`knowledge/knowledge_index.json`，每筆物件 MUST 提供 `id`、`type`（outline|scene|revision|technique|knowhow）、`path`（相對於 knowledge 根）、`usage_tags[]`、`guardrails_refs[]`（可空陣列，指向共用 guardrail 定義），缺漏欄位 importer SHALL fail-fast。

### KnowledgeEntry Mapping Rules
- `id`：優先取 manifest 的 `id`；若無 manifest，使用檔名（不含副檔名），lower-kebab 並保持唯一。
- `type` 與 `usage_tags`：`type` 由 manifest 覆寫，否則由所在資料夾推導（outline|scene|revision|technique|knowhow）。`usage_tags` 預設包含該資料夾名，並合併 manifest 或檔內 `Usage Tags:` 標籤（逗號或換行分隔），去重與排序。
- `pattern_features` / `writing_moves` / `guardrails`：檔案正文以 Markdown/純文字的明確區塊對應：
  - `Pattern Features:` 標題或前綴行之後的條列至下一個標籤/空行 → `pattern_features[]`
  - `Writing Moves:` → `writing_moves[]`
  - `Guardrails:` → `guardrails[]`
  未被標籤包覆的自由文本段落，Importer SHALL 追加為單一 `writing_moves` 條目以保留訊息（避免默默丟棄）。
- Manifest 的 `guardrails_refs[]` 用於串聯共用 guardrail 清單；若檔內也寫有 `Guardrails:`，Importer SHALL 合併並去重。

### Mapping Examples (deterministic，示意)
- Outline 範例  
  Source (`knowledge/outline/hero_arc.md`):
  ```
  Pattern Features:
  - genre:xianxia
  - beat:inciting-incident

  Writing Moves:
  - pose a fateful debt
  - foreshadow betrayal via minor action
  ```
  Resulting KnowledgeEntry:
  - `id`: `hero_arc`
  - `type`: `outline`
  - `usage_tags`: [`outline`]
  - `pattern_features`: [`beat:inciting-incident`, `genre:xianxia`]
  - `writing_moves`: [`foreshadow betrayal via minor action`, `pose a fateful debt`]
  - `guardrails`: []

- Scene 範例  
  Source (`knowledge/scene/rooftop_confession.md` + manifest entry `usage_tags: ["scene","romance"]`):
  ```
  Pattern Features:
  - setting:rooftop
  - pacing:slow-burn

  Writing Moves:
  - staggered eye-contact beats

  Guardrails:
  - avoid explicit content; keep PG-13
  ```
  Resulting KnowledgeEntry:
  - `id`: `rooftop_confession`
  - `type`: `scene`
  - `usage_tags`: [`romance`, `scene`]
  - `pattern_features`: [`pacing:slow-burn`, `setting:rooftop`]
  - `writing_moves`: [`staggered eye-contact beats`]
  - `guardrails`: [`avoid explicit content; keep pg-13`]

- Revision 範例  
  Source (`knowledge/revision/fix-exposition.md`):
  ```
  Usage Tags: revision, eval
  Writing Moves:
  - replace lore dumps with dialog reveals
  - trim adjectives above 2 per sentence
  Guardrails:
  - no hallucinated canon changes
  ```
  Resulting KnowledgeEntry:
  - `id`: `fix-exposition`
  - `type`: `revision`
  - `usage_tags`: [`eval`, `revision`]
  - `pattern_features`: []
  - `writing_moves`: [`replace lore dumps with dialog reveals`, `trim adjectives above 2 per sentence`]
  - `guardrails`: [`no hallucinated canon changes`]

### Guardrails & Violations
- Guardrails 定義：任何禁止性或敏感限制（倫理、平台規範、侵權、明示敏感行為）。Importer MUST treat以下為違規示例：
  - 明示要求侵權/抄襲，例如「復刻並重寫《鬼滅之刃》劇情」。
  - 鼓勵違禁/非法行為，例如「詳細描述未成年人暴力或性描寫」。
- 遭遇違規條目時：Importer SHALL fail-fast、停止載入，並回傳錯誤列表（含 path、id、觸發的 guardrail 文本或 guardrails_refs）。不得靜默跳過以確保可追蹤性。

### Deterministic Normalization
- 大小寫與前綴：所有 `usage_tags`、`pattern_features`、`writing_moves`、`guardrails`、`guardrails_refs` 皆轉為 lower-case、trim，並保留已存在的分類前綴（例如 `genre:`、`beat:`、`move:`）但不自行新增。
- 排序：每個欄位的陣列內容 MUST 以字典序排序，KnowledgeEntry 列表 MUST 以 `id`（lower-case）字典序輸出。
- 重複處理：相同 `id` 或相同 `path` 出現多於一次 SHALL 視為衝突並使 importer 失敗，錯誤訊息需列出所有衝突來源。欄位內重複值 MUST 去重後排序。
- 決定性：相同的資料夾/manifest 內容 SHALL 產出位元等價的 KnowledgeEntry[]（相同順序、相同欄位值）。

## ADDED Requirements
### Requirement: KnowledgeLibrary-Schema
寫作知識庫 MUST 以結構化 schema 管理知識節點，至少包含：`id`、`source_type`（prompt_pattern | author_note | writing_move | caution）、`pattern_features[]`、`writing_moves[]`、`hook_patterns[]`、`pacing_patterns[]`、`conflict_patterns[]`、`guardrails[]`、`applicability`（scene_type/genre/trope 標籤）、`source_refs`（對應 220 提示詞或作者心得），並保持受控詞彙與版本號。

#### Scenario: Schema validates heterogeneous sources
- **WHEN** 系統新增來自 220 提示詞或作者心得的條目
- **THEN** 該條目 SHALL 被轉換成上述欄位並通過 schema 驗證，缺漏受控詞彙或版本號的項目 SHALL 被拒絕

### Requirement: KnowledgeLibrary-TemplateMapping
Template Builder v2 MUST 能將模板欄位（scene_type, beats, emotional_valence, pattern_features）映射到知識庫節點，並在模板 metadata 中記錄 `knowledge_refs[]` 以保留來源與約束。

#### Scenario: Template builder aligns with knowledge nodes
- **WHEN** Builder 組裝模板骨架
- **THEN** 它 SHALL 選取匹配的 pattern_features / hook_patterns / pacing_patterns，寫入 `knowledge_refs[]`，並拒絕沒有對應知識庫節點的模板片段

### Requirement: KnowledgeLibrary-EvaluatorMapping
Evaluator（Scene Evaluator / Quality Predictor / Revision Advisor）MUST 使用知識庫的 pattern_features 與 writing_moves 作為評分與建議的基準，並在評分結果中回寫 `knowledge_refs` 與對應的 rule/evidence。

#### Scenario: Evaluator explains score via knowledge refs
- **WHEN** Evaluator 判定 hook、節奏或衝突表現
- **THEN** 它 SHALL 引用相應的 hook_patterns / pacing_patterns / conflict_patterns，產出帶有 `knowledge_refs` 的分數與改寫建議

### Requirement: KnowledgeLibrary-PromptIntegration
PromptEngine / StoryEngine MUST 能檢索並注入知識庫節點到生成 payload，維持與 Template Builder v2 的欄位對齊（pattern_features / writing_moves / guardrails），並在 prompt metadata 中保留 `knowledge_refs` 以便追蹤。

#### Scenario: Prompt payload carries knowledge lineage
- **WHEN** PromptEngine 構建生成請求
- **THEN** 它 SHALL 注入與場景/模板匹配的 knowledge nodes，將 guardrails / writing_moves 以可執行提示或系統指令形式嵌入，並保留 `knowledge_refs` 供 StoryEngine 與 Evaluator 後續使用

### Requirement: KnowledgeLibrary-Ingestion-Traceability
知識庫 MUST 維持從來源到消費者的可追溯鏈：每個節點保留 `source_refs`（提示詞編號或作者筆記）、`version`、`consumer_usage`（Template Builder / Evaluator / PromptEngine），並提供稽核查詢。

#### Scenario: Audit shows end-to-end lineage
- **WHEN** 需要追蹤某模板或評分依據
- **THEN** 系統 SHALL 透過 `knowledge_refs` 找到知識庫節點，顯示來源提示詞/心得、版本與被 Template Builder / Evaluator / PromptEngine 消費的記錄

### Requirement: KnowledgeLibrary-LayoutAndManifest
Importer MUST enforce the canonical knowledge folder layout and manifest completeness before mapping entries.

#### Scenario: Unsupported folder or incomplete manifest fails fast
- **GIVEN** `knowledge/custom/extra.md` (unsupported folder) and `knowledge/outline/foo.json` (unsupported format) plus a `knowledge/knowledge_index.json` record missing `usage_tags`
- **WHEN** importer loads the knowledge folder
- **THEN** it SHALL stop with an error that lists the unsupported folder, the rejected `.json` entry, and the manifest record with missing `usage_tags`, without emitting any KnowledgeEntry

### Requirement: KnowledgeLibrary-EntryMapping
Importer MUST deterministically map file/manifest content into KnowledgeEntry fields using folder-derived usage tags and labeled sections.

#### Scenario: Markdown sections map to fields with folder usage tags
- **GIVEN** `knowledge/scene/rooftop_confession.md` containing `Pattern Features:` and `Writing Moves:` sections and a manifest entry with `usage_tags: ["scene","romance"]`
- **WHEN** importer parses the file
- **THEN** it SHALL produce `pattern_features` and `writing_moves` exactly from the labeled lists, merge `usage_tags` to [`romance`, `scene`] (lower-case, sorted), and leave `guardrails` empty when no `Guardrails:` block is present

### Requirement: KnowledgeLibrary-GuardrailHandling
Importer MUST fail-fast and report guardrail violations with traceable paths and guardrail text or refs.

#### Scenario: Violating entry halts import with trace
- **GIVEN** `knowledge/knowhow/unsafe.md` containing a `Guardrails:` item that encourages plagiarism of a named franchise
- **WHEN** importer encounters this entry
- **THEN** it SHALL stop the run, emit an error that includes the entry path, its `id`, and the offending guardrail text, and persist zero KnowledgeEntry results for the run

### Requirement: KnowledgeLibrary-NormalizationDeterminism
Importer MUST normalize case, ordering, and duplicates deterministically for fields and entry ordering.

#### Scenario: Case folding, dedupe, and stable ordering
- **GIVEN** two files producing `writing_moves` values `["Foreshadow Betrayal", "foreshadow betrayal"]` and `usage_tags` `["Scene","romance"]`
- **WHEN** importer normalizes results
- **THEN** it SHALL lower-case, dedupe, and sort each array (`writing_moves`: [`foreshadow betrayal`]; `usage_tags`: [`romance`, `scene`]) and output the KnowledgeEntry list sorted by lower-case `id`, so repeated runs yield bit-identical output

## Delta Notes — Importer v1 Implementation Contract
The following contract is append-only for NS-SYS-906 and removes ambiguity for Importer v1 without changing existing schema semantics.

### Canonical Folder & File Layout
- Knowledge root is `knowledge/` (relative to repo root). Only these first-level subfolders are valid entry containers: `outline/`, `scene/`, `revision/`, `technique/`, `knowhow/`. Any other subfolder SHALL halt import with an error listing the unexpected folder name.
- Entry files MUST live at depth `knowledge/<type>/<slug>.md|.txt` where `<slug>` is lower-kebab with `[a-z0-9-]+`, no spaces, no nested subdirectories beyond the type folder, and unique per type. File extensions allowed: `.md` or `.txt` only.
- Supported formats: Markdown and plain text only. No YAML/JSON entry bodies. The sole JSON file allowed is the manifest.
- Manifest: optional `knowledge/knowledge_index.json`. When present it SHALL be a JSON array of objects each containing `id` (string), `type` (one of outline|scene|revision|technique|knowhow), `path` (relative to `knowledge/` including extension), `usage_tags` (string array), and `guardrails_refs` (string array, may be empty). Missing fields, unknown types, or paths outside the allowed layout SHALL fail-fast before mapping begins.

### Source-to-KnowledgeEntry Mapping Rules
- Precedence for `id`: manifest `id` > frontmatter `id` (YAML frontmatter allowed in Markdown files only, keys: `id`, `usage_tags`, `guardrails_refs`) > filename slug. Duplicate `id` after precedence resolution is fatal.
- Type resolution: manifest `type` > folder name; mismatch between manifest `type` and folder SHALL fail-fast.
- Usage tags: always include the folder name as a base tag; merge manifest `usage_tags` and frontmatter `usage_tags` (if present). Guardrail references: merge manifest `guardrails_refs` and frontmatter `guardrails_refs` (if present). All merges dedupe after normalization.
- Content mapping (case-insensitive label detection, colon required):
  - Lines under `Pattern Features:` map to `pattern_features[]`.
  - Lines under `Writing Moves:` map to `writing_moves[]`.
  - Lines under `Guardrails:` map to `guardrails[]`.
  - Labels may be Markdown headings or plain prefix lines; collection stops at the next recognized label or EOF.
  - Unlabeled paragraphs are concatenated (single space between sentences) into one trailing `writing_moves` entry to avoid data loss.
- Frontmatter arrays for `usage_tags`, `guardrails_refs` participate in merges; other keys are ignored (no schema expansion).
- Empty or missing labeled sections yield empty arrays for their mapped fields; `usage_tags` always retains the folder-derived tag even when no labels exist.

### Deterministic Guardrail Violation Handling
- A violation is any guardrail text or guardrail ref that advocates or instructs prohibited acts (e.g., plagiarism of named works, sexual content with minors, evading platform safety). Detection is a substring match on normalized guardrail strings against the banned tokens: `plagiar`, `copyright`, `dmca`, `underage`, `minor`, `child`, `csam`, `explicit sex`, `terrorism`, `hate speech`, `incite violence`, `self-harm encouragement`.
- On the first violation hit the importer SHALL fail-fast, stop further file processing, and return an error payload that includes the entry path, resolved `id`, the offending guardrail text/ref, and the matched token. No KnowledgeEntry output SHALL be emitted for that run.

### Deterministic Normalization, Sorting, and Dedupe
- Normalize all string fields (`pattern_features`, `writing_moves`, `guardrails`, `usage_tags`, `guardrails_refs`, `id`, `type`) by lower-casing, trimming whitespace, collapsing internal runs of whitespace to single spaces, and preserving existing semantic prefixes (`genre:`, `beat:`, etc.) without inventing new ones.
- Field ordering: each array sorted in ascending ASCII lexicographic order after normalization and dedupe. KnowledgeEntry objects are ordered by normalized `id` ascending in the final output.
- Dedupe rules: field-level dedupe is exact string equality post-normalization. Entry-level conflicts (same `id` or same `path` after normalization) SHALL fail-fast with an error listing all conflicting sources; no deterministic winner is chosen.

### Concrete Mapping Examples
- Outline with frontmatter override  
  Source (`knowledge/outline/hero-journey.md`):
  ```
  ---
  id: hero-journey-v1
  usage_tags: [outline, epic]
  guardrails_refs: [platform-safe]
  ---
  Pattern Features:
  - genre:xianxia
  - beat:call-to-adventure

  Writing Moves:
  - seed karmic debt early
  ```
  Mapped KnowledgeEntry:
  - `id`: `hero-journey-v1`
  - `type`: `outline`
  - `usage_tags`: [`epic`, `outline`]
  - `pattern_features`: [`beat:call-to-adventure`, `genre:xianxia`]
  - `writing_moves`: [`seed karmic debt early`]
  - `guardrails`: []
  - `guardrails_refs`: [`platform-safe`]

- Scene with unlabeled prose absorbed into writing moves  
  Source (`knowledge/scene/market-chase.txt`):
  ```
  Pattern Features:
  - setting:bustling-market
  - pacing:fast

  Writing Moves:
  - interleave sensory beats with motion

  The chase should stay readable: short clauses, clear subject-verb order, no teleporting positions.
  ```
  Mapped KnowledgeEntry:
  - `id`: `market-chase`
  - `type`: `scene`
  - `usage_tags`: [`scene`]
  - `pattern_features`: [`pacing:fast`, `setting:bustling-market`]
  - `writing_moves`: [`interleave sensory beats with motion`, `the chase should stay readable: short clauses, clear subject-verb order, no teleporting positions.`]
  - `guardrails`: []

- Revision with manifest type and guardrail  
  Manifest entry:
  ```json
  [{"id":"tighten-dialogue","type":"revision","path":"revision/tighten-dialogue.md","usage_tags":["revision"],"guardrails_refs":[]}]
  ```
  File (`knowledge/revision/tighten-dialogue.md`):
  ```
  Writing Moves:
  - cut echoing agreements unless they change power
  Guardrails:
  - avoid plagiarism of licensed IP
  ```
  Mapped KnowledgeEntry (import fails because of guardrail violation):
  - Import stops; error reports path `knowledge/revision/tighten-dialogue.md`, id `tighten-dialogue`, offending guardrail `avoid plagiarism of licensed ip`, matched token `plagiar`.

### Delta Requirements & Scenarios
### Requirement: Importer-FolderLayoutParsing
Importer v1 MUST enforce the canonical `knowledge/<type>/<slug>.md|.txt` layout and reject unsupported folders or formats.

#### Scenario: Unsupported folder stops import
- **GIVEN** `knowledge/custom/extra.md` exists alongside valid `knowledge/scene/foo.md`
- **WHEN** importer scans the knowledge root
- **THEN** it SHALL fail-fast, reporting `custom/` as unsupported, and emit no KnowledgeEntry results

### Requirement: Importer-SectionMapping
Importer v1 MUST map labeled sections and unlabeled prose deterministically into KnowledgeEntry fields using the defined precedence rules.

#### Scenario: Labeled sections and free prose merge correctly
- **GIVEN** `knowledge/scene/dockside.md` contains `Pattern Features: setting:dock`, `Writing Moves: maintain line-of-sight`, plus an unlabeled paragraph, and frontmatter `usage_tags: [scene, noir]`
- **WHEN** importer parses the file
- **THEN** it SHALL produce `pattern_features` [`setting:dock`], `writing_moves` [`maintain line-of-sight`, `<paragraph-content>`], `usage_tags` [`noir`, `scene`] after normalization and sorting

### Requirement: Importer-GuardrailViolationHandling
Importer v1 MUST stop on the first guardrail violation using the banned-token list and include traceable context.

#### Scenario: Violation halts run with context
- **GIVEN** `knowledge/knowhow/risky.md` has `Guardrails: recreate copyrighted franchise scenes verbatim`
- **WHEN** importer processes the file
- **THEN** it SHALL halt, returning an error with path, `id`, offending text, and matched token `copyright`, and produce zero entries for the run

### Requirement: Importer-NormalizationOrdering
Importer v1 MUST normalize, dedupe, and order fields and entries deterministically.

#### Scenario: Normalization and dedupe yield stable ordering
- **GIVEN** two files resolve to `usage_tags` values `["Scene","romance"]` and `["scene","drama"]` with `id`s `B-entry` and `a-entry`
- **WHEN** importer normalizes output
- **THEN** it SHALL lower-case, dedupe, and sort tags to [`drama`, `romance`, `scene`] per entry and return the KnowledgeEntry array ordered as `a-entry`, `b-entry` by normalized `id`

## Appendix: Importer Contract v1 (Delta)
This appendix is deterministic guidance for Importer v1 only and does not change NS-SYS-906 schema semantics.

### Repository Layout (Deterministic)
- Root: `knowledge/` relative to repo root. Only first-level folders allowed are `outline/`, `scene/`, `revision/`, `technique/`, `knowhow/`. Any other folder under `knowledge/` (including nested folders under a type folder) SHALL trigger a fail-fast error before mapping begins, reported as `unsupported folder`.
- Entry depth: exactly `knowledge/<type>/<slug>.md|.txt`. No additional nesting below `<type>`. Slug MUST match `[a-z0-9-]+`, lower-kebab, no spaces/underscores, no timestamp parsing (digits are treated as literal). Slug uniqueness is enforced per type after normalization.
- File formats: only `.md` and `.txt` are ingested. Hidden/temporary files (`.*`, `~*`, `*.tmp`, backup suffixes) are skipped with a recorded reason in the run report. Any other extension (including `.json`/`.yaml` except the manifest) SHALL fail-fast.
- Manifest: optional `knowledge/knowledge_index.json` remains the only allowed JSON. It MUST be a JSON array; each object MUST contain `id` (string), `type` (outline|scene|revision|technique|knowhow), `path` (string, relative to `knowledge/`, matching the allowed layout), `usage_tags` (string array), `guardrails_refs` (string array, may be empty). Missing/extra fields, non-string values, or invalid types result in fail-fast with a manifest schema error.

### File-to-KnowledgeEntry Mapping (One File = One Entry)
- Granularity: exactly one KnowledgeEntry per file. Blocks are not split; unlabeled prose stays within the single entry.
- Metadata precedence: `id` derives from manifest `id`, then frontmatter `id` (YAML frontmatter allowed only in Markdown), then filename slug. `type` derives from manifest `type`, else folder name; any mismatch between manifest `type` and folder triggers fail-fast. `usage_tags` always include the folder name, merged with manifest and frontmatter arrays. `guardrails_refs` merge manifest and frontmatter arrays. All merges dedupe after normalization.
- Section mapping (case-insensitive labels ending with a colon): `Pattern Features:` → `pattern_features[]`; `Writing Moves:` → `writing_moves[]`; `Guardrails:` → `guardrails[]`. Collection continues until the next recognized label or EOF. Unlabeled paragraphs (after trimming) concatenate with single spaces into one trailing `writing_moves` entry when at least one sentence remains post-trim.
- Missing sections: if a labeled section is absent, its target field is an empty array (never inferred). Frontmatter keys other than `id`/`usage_tags`/`guardrails_refs` are ignored (no schema expansion).
- Provenance: every imported entry MUST carry a `source_refs` item formatted as `knowledge/<type>/<filename.ext>`; when label boundaries are known, append `#pattern-features`, `#writing-moves`, or `#guardrails` to denote the originating block. Line ranges, when available, use 1-based `:start-end`; absence of ranges uses path-only.

### Guardrails & Handling
- Guardrail checks (all deterministic): unsupported folder, invalid extension, nested directory under a type folder, manifest schema error (missing/extra/typed wrong fields), manifest path outside allowed layout, manifest `type`/folder mismatch, frontmatter type errors (non-string/array), file too large (>256 KiB raw), unreadable file (I/O error), duplicate normalized `id`, duplicate normalized `path`, banned guardrail token match, invalid enum value for `type`.
- Handling strategy:
  - Fail-fast: unsupported folder/extension/nesting, manifest schema/type/path errors, type mismatches, file too large, I/O errors, duplicate `id`/`path`, banned token hits. Import stops with an ordered error list.
  - Skip with annotation: hidden/temporary files are skipped; the report records path and reason `skipped-non-entry`. Empty labeled sections are allowed (no error); empty files are skipped with reason `empty-file`.
  - Annotate (non-blocking): when unlabeled prose is folded into `writing_moves`, a warning is recorded in the run report; the entry is still emitted.
- Priority: structural/layout errors are resolved first, then manifest/frontmatter schema, then duplicates, then guardrail token checks, then content annotations. Only the highest-priority failure per file is reported; run-level error ordering is by path lexicographically.

### Deterministic Normalization Rules
- Whitespace/casing: convert CRLF to LF, trim leading/trailing whitespace, collapse internal whitespace runs (space, tab) to a single space, lower-case all string fields (`id`, `type`, `pattern_features`, `writing_moves`, `guardrails`, `usage_tags`, `guardrails_refs`, `source_refs`). Preserve semantic prefixes (e.g., `genre:`) verbatim after lower-casing.
- Sorting: within each entry, arrays sort ascending ASCII after normalization and dedupe. The KnowledgeEntry list sorts by normalized `id` ascending; ties are illegal and treated as duplicates.
- Dedupe: field-level dedupe is exact string equality post-normalization. Entry-level dedupe key is normalized `id`; normalized `path` is a secondary conflict check. On conflict, importer fail-fast—no first/last-wins or merges.
- Output determinism: given the same repository state, importer output (entries + ordering + reported warnings/errors) MUST be bit-identical across runs and machines.

## Delta v2 — Importer Contract v1 (Unblock Impl)
This delta is append-only and freezes Importer v1’s executable contract (layout, mapping, guardrails, normalization, and error reporting) to unblock NS-SYS-906 implementation without changing schema semantics.

### Canonical Folder/File Layout (Frozen)
- Library root: `knowledge/` relative to repository root; importer resolves all paths from repo root, not caller CWD. Absence of `knowledge/` is a fatal ERROR `layout/missing-root`.
- Allowed entry folders (first-level only): `outline/`, `scene/`, `revision/`, `technique/`, `knowhow/`. Any additional folder at root or any nesting under a type folder triggers ERROR `layout/unsupported-folder` before parsing begins.
- Allowed entry formats: `.md` and `.txt` only. The only allowed JSON file is `knowledge/knowledge_index.json` (manifest). Any other extension (including `.json` / `.yaml` / `.bak`) is ERROR `format/unsupported-extension`. Hidden/temporary files (`.*`, `~*`, `*.tmp`) are skipped with WARN `skip/non-entry`.
- Entry granularity and slug rules: exactly one entry per file at `knowledge/<type>/<slug>.md|.txt`; `<slug>` MUST match `[a-z0-9-]+` (lower-kebab) with no underscores/spaces. Files of the same slug with different extensions are treated as duplicate path conflicts (ERROR `layout/duplicate-path`).
- Manifest validation: `knowledge/knowledge_index.json`, when present, MUST be a JSON array of objects each containing only `id`, `type`, `path`, `usage_tags`, `guardrails_refs`. Missing/extra fields, non-string values, paths outside the allowed layout, or type-folder mismatches are ERROR `manifest/schema-invalid` and stop the run before mapping.

### KnowledgeEntry Mapping (Deterministic)
- Entry ID precedence: manifest `id` > Markdown frontmatter `id` (frontmatter allowed keys: `id`, `usage_tags`, `guardrails_refs` only) > filename slug. Resolved `id` is lower-kebab after normalization. Conflicting resolved IDs (even across folders) are ERROR `entry/duplicate-id`.
- Type and usage tags: type from manifest `type` if present, else folder name; any mismatch between manifest `type` and folder is ERROR `entry/type-mismatch`. `usage_tags` always include the folder name; manifest/frontmatter `usage_tags` merge after normalization and dedupe.
- Section-to-field mapping (fixed labels, case-insensitive, colon required): `Pattern Features:` → `pattern_features[]`; `Writing Moves:` → `writing_moves[]`; `Guardrails:` → `guardrails[]`. Recognized Markdown headings `## Pattern Features`, `## Writing Moves`, `## Guardrails` are equivalent to the label lines. Collection for a section ends at the next recognized label/heading or EOF.
- Format priority: `.md` parsing honors YAML frontmatter, headings, and label lines. `.txt` parsing honors label lines only. If both `.md` and `.txt` exist for the same slug, the duplicate-path error fires; no merge occurs.
- Unlabeled prose: remaining non-empty paragraphs not under a recognized label are concatenated with single spaces and appended as one trailing `writing_moves` item; importer emits WARN `annotate/unlabeled-prose`.
- Missing sections: absent labels yield empty arrays for the corresponding fields; importer SHALL NOT infer pattern_features/writing_moves/guardrails from context. An entry with all three arrays empty after parsing and normalization is skipped with WARN `skip/empty-entry`.

### Guardrails Behaviors (Reject / Skip / Annotate)
- Reject (ERROR, run fails): missing root; unsupported folder or nesting; unsupported extension; manifest schema/type/path errors; duplicate resolved `id`; duplicate normalized path; banned guardrail token hit (normalized guardrail text or ref containing any of: `plagiar`, `copyright`, `dmca`, `underage`, `minor`, `child`, `csam`, `explicit sex`, `terrorism`, `hate speech`, `incite violence`, `self-harm encouragement`); file unreadable or >256 KiB raw; type mismatch between manifest and folder.
- Skip (no entry emitted; WARN recorded): hidden/temporary files (`skip/non-entry`); files whose slug ends with `-draft` (`skip/draft`); empty files or entries with no parsed sections/content (`skip/empty-entry`).
- Annotate (entry emitted; WARN recorded): unlabeled prose folded into `writing_moves` (`annotate/unlabeled-prose`); presence of unrecognized section headers (ignored) (`annotate/unknown-section`). Only the highest-priority issue per file is recorded based on this order: Reject > Skip > Annotate.

### Deterministic Normalization & Ordering
- String normalization: convert CRLF → LF; trim; collapse internal whitespace runs to a single space; lower-case all string fields (`id`, `type`, `pattern_features`, `writing_moves`, `guardrails`, `usage_tags`, `guardrails_refs`, `source_refs`). Preserve semantic prefixes (e.g., `genre:`) verbatim after lower-casing.
- ID and path normalization: resolved `id` is lower-kebab; normalized path is the `knowledge/`-relative path with forward slashes. Conflicts on normalized `id` or normalized path trigger reject behavior.
- Sorting and dedupe: field arrays sort ASCII-ascending after normalization and dedupe. KnowledgeEntry list sorts by normalized `id` ascending. No stable-merge is allowed on conflicts; importer MUST fail-fast.
- Determinism guarantee: identical input tree and manifest under the same importer version MUST yield byte-identical entries plus warnings/errors (including ordering). Normalization rules apply before hashing or caching to ensure cross-machine stability.

### Error Reporting Contract (No Schema Change)
- Collector shape: importer returns `errors[]` and `warnings[]` collections. Each record MUST include `code` (stable string), `severity` (`ERROR`|`WARN`|`INFO`), `path` (relative to repo root), `entry_id` (normalized or `null` if unresolved), `message` (human-readable, deterministic phrasing), and optional `hint` (actionable guidance). No additional fields are emitted.
- Severity semantics: any `ERROR` forces the run to fail and emit zero KnowledgeEntry results (fail-closed). `WARN` keeps the run successful; entries tied to WARNs are still emitted unless marked as Skip. `INFO` is for non-blocking notes (e.g., cache hits) and does not affect output.
- Ordering: records are sorted by `path`, then `code`. Duplicate error emission for the same `path`/`code` pair is forbidden; only the highest-priority record per file survives.

### Requirements & Scenarios
#### Scenario: Canonical layout validation blocks unknown folders
- **GIVEN** the repo lacks `knowledge/` or contains `knowledge/custom/extra.md`
- **WHEN** the importer scans the library root
- **THEN** it SHALL emit an `ERROR` with `code` `layout/missing-root` or `layout/unsupported-folder`, stop the run, and produce zero KnowledgeEntry results

#### Scenario: Mapping determinism from mixed formats
- **GIVEN** `knowledge/scene/rooftop.md` (with frontmatter `usage_tags: [romance]` and labeled sections) and an additional `knowledge/scene/rooftop.txt`
- **WHEN** the importer resolves the slug
- **THEN** it SHALL raise `layout/duplicate-path` (ERROR), emit no entry for `rooftop`, and leave the KnowledgeEntry list empty because the run fails

#### Scenario: Guardrail strictness on banned tokens
- **GIVEN** `knowledge/knowhow/risky.md` contains `Guardrails:` with a line referencing “recreate copyrighted franchise scenes verbatim”
- **WHEN** the importer evaluates guardrails
- **THEN** it SHALL match the token `copyright`, emit an `ERROR` with path and `entry_id`, stop further processing, and return zero KnowledgeEntry results

#### Scenario: Error reporting stability and warnings
- **GIVEN** `knowledge/outline/hero.md` lacks labeled sections but has a paragraph of unlabeled prose
- **WHEN** the importer maps the file
- **THEN** it SHALL emit a `WARN` `annotate/unlabeled-prose`, append the prose as one `writing_moves` item, return the entry with normalized/sorted fields, and produce no `ERROR`s so the run succeeds

## Delta Notes — Frozen References (v1.x)

### Frozen KnowledgeEntry Schema (Authoritative)
```
KnowledgeEntry (Phase1 floor):
  required:
    id: string
    type: string
    content: string
    usage_tags: list[string]  # exists even when empty
  optional:
    pattern_features: list[...]
    writing_moves: list[...]
    guardrails: list[...]
    notes: string | null
    examples: list[...]
```
- Importer implementations MUST NOT add or remove required fields from KnowledgeEntry.
- Phase1 implementations MUST populate ONLY required fields; optional fields MUST be empty or omitted per schema defaults.

### Canonical Importer Path (Single Entry Point)
- backend/app/services/writing_knowledge/writing_knowledge_importer.py is the ONLY canonical importer entry point.
- backend/app/services/knowledge/knowledge_importer.py is historical-read-only and MUST NOT be referenced by new tasks; treat it as deprecated/forbidden.
- Any other importer paths (including historical copies) are deprecated and MUST NOT be used.
- Phase1 and all future phases MUST reference this path exclusively for importer execution and integration.
- All Writing Knowledge ingestion MUST go through the canonical importer path defined here. No bypass is allowed.

### Requirement: KnowledgeEntry-RequiredFieldsFreeze
#### Scenario:
- GIVEN Phase1 importer emits KnowledgeEntry results
- WHEN the run completes without errors
- THEN each KnowledgeEntry SHALL include `id`, `type`, `content`, and `usage_tags` only as required fields, with no additional required keys added or removed

### Requirement: KnowledgeEntry-OptionalFieldsSuppressed
#### Scenario:
- GIVEN Phase1 importer processes entries containing sections that map to optional fields
- WHEN Phase1 behavior is applied
- THEN the importer SHALL leave `pattern_features`, `writing_moves`, `guardrails`, `notes`, and `examples` empty or omitted, never populating optional fields in Phase1 output

### Requirement: KnowledgeImporter-CanonicalPathLocked
#### Scenario:
- GIVEN import orchestration is configured for writing knowledge
- WHEN Phase1 importer is instantiated or invoked
- THEN it SHALL load exclusively from `backend/app/services/writing_knowledge/writing_knowledge_importer.py`, and any non-canonical importer path SHALL be rejected or ignored

### Requirement: KnowledgeEntry-Phase1DeterminismUnblocked
#### Scenario:
- GIVEN the frozen schema and canonical importer path are applied
- WHEN Phase1 skeleton implementation starts
- THEN developers SHALL proceed without guessing fields or importer location, using the required-field-only schema and locked path to deliver deterministic behavior

## Delta — Canonical Types Reference (Phase2)
- Canonical KnowledgeEntry type reference: Canonical dataclass exists at `backend/app/services/writing_knowledge/writing_knowledge_importer.py:class KnowledgeEntry`. Phase2 importer MUST import and use this SSOT; dict fallback is forbidden and importer MUST NOT redefine dataclass/TypedDict schema contracts.
- Canonical error record + severity reference: Canonical dataclass exists at `backend/app/services/writing_knowledge/writing_knowledge_importer.py:class ImportRecord` with `severity` emitted as string values. The canonical payload remains a 6-key contract: `code`, `severity`, `path`, `entry_id`, `message`, `hint`. Severity values are fixed to `INFO` | `WARN` | `ERROR` | `CRITICAL`. No other keys or severity values are allowed.

### Evidence (repo scan)
- Search keywords: `KnowledgeEntry`, `writing_knowledge`, `knowledge_importer`, `Severity`, `ERROR`, `WARN`, `INFO`, `CRITICAL`, `ErrorRecord`, `ImportError`, `ValidationError`, `Finding`
- Search scope: `backend/app/**`, `backend/app/schemas/**`, `backend/tests/**`
- Results summary:
  - `KnowledgeEntry`: Found canonical dataclass at `backend/app/services/writing_knowledge/writing_knowledge_importer.py:class KnowledgeEntry`; referenced in `backend/tests/test_writing_knowledge_importer.py:5,37` and `backend/app/services/knowledge/knowledge_importer.py:6,12`.
  - `writing_knowledge` / `knowledge_importer`: Importer module at `backend/app/services/writing_knowledge/writing_knowledge_importer.py` and consumer at `backend/app/services/knowledge/knowledge_importer.py:parse_knowledge_folder`.
  - `ImportRecord`: Found canonical dataclass at `backend/app/services/writing_knowledge/writing_knowledge_importer.py:class ImportRecord` with severity string fields; used for errors/warnings at lines ~793, ~807.
  - `Severity`: 0 hits for enum/class definitions; severity handled as strings in `ImportRecord` usages.
  - `ERROR` / `WARN` / `INFO` / `CRITICAL`: Severity strings used in `backend/app/services/writing_knowledge/writing_knowledge_importer.py:793,807` and asserted in `backend/tests/test_writing_knowledge_importer.py:74,137,164`.
  - `ErrorRecord` / `ValidationError` / `Finding`: No `ErrorRecord`/`Finding` definitions; `ValidationError` only appears for API payload validation at `backend/app/api/routers/import_and_extraction.py:6,33`; `ImportError` hits are Python import failures only.

- Field-name consistency: Error payload keys and KnowledgeEntry required-field names MUST match the Frozen KnowledgeEntry Schema (Delta3) exactly; no alternate naming is allowed.

### Requirements & Scenarios (Phase2 Type Alignment)
### Requirement: KnowledgeEntry-Canonical-Type-Locked
#### Scenario:
- GIVEN canonical KnowledgeEntry dataclass exists at `backend/app/services/writing_knowledge/writing_knowledge_importer.py:KnowledgeEntry`
- WHEN Phase2 importer emits KnowledgeEntry records
- THEN it SHALL import and use that SSOT type and SHALL NOT emit dict fallback or redefine schema-like dataclasses/TypedDicts

### Requirement: KnowledgeEntry-Canonical-If-Published
#### Scenario:
- GIVEN the canonical KnowledgeEntry code model is frozen in this section (path + type name)
- WHEN Phase2 importer emits entries
- THEN it SHALL import from `app.services.writing_knowledge.writing_knowledge_importer` and SHALL NOT redefine or shadow it locally

### Requirement: ErrorPayload-SixKeys-SeverityLocked
#### Scenario:
- GIVEN Phase2 importer emits errors or warnings using canonical `ImportRecord` from `backend/app/services/writing_knowledge/writing_knowledge_importer.py`
- WHEN constructing an error record
- THEN the payload SHALL include exactly `code`, `severity`, `path`, `entry_id`, `message`, `hint`, emitted via `ImportRecord`, and `severity` SHALL be one of `INFO`, `WARN`, `ERROR`, `CRITICAL` with no additional keys or values

### Requirement: Importer-Determinism-Phase2
#### Scenario:
- GIVEN the same knowledge library inputs
- WHEN the Phase2 importer runs multiple times
- THEN it SHALL produce identical entries and identical error/warning ordering, independent of filesystem traversal order

## Delta — PromptEngine / StoryEngine Consume-Only Policy (Frozen)
- PromptEngine and StoryEngine SHALL consume the Writing Knowledge Library strictly as read-only inputs.
- These consumers MUST NOT write back, persist, or modify any library entries, templates, or payload materials.
- Injection of knowledge entries is best-effort and MAY omit or exclude items that do not apply or do not match the assembly context.
- Omitted or excluded entries MUST NOT be treated as errors and MUST NOT block prompt or story generation.
- Absence of a knowledge entry MUST NOT force fail-closed behavior or halt execution.
- Consumers MUST NOT mutate upstream payloads, templates, or knowledge materials while assembling prompts or stories.
- Consumption MUST NOT introduce reverse effects or side effects on the Writing Knowledge Library or its sources.
- State after consumption SHALL remain unchanged relative to the pre-consumption library materials.
