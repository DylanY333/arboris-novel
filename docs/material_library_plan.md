# 素材庫規劃（初版）

## 目標
- 提供專屬於非小說文本的知識倉庫，例如武器、宗教、術法、古代歷史資料與寫作技巧。
- 與小說導入流程解耦，讓作者可隨時引用/關聯整理好的素材到任意專案。
- 支援混合格式逐步導入（`.doc`、`.txt`、`.pdf`、`.epub` 等），並預留後續分類、OCR、LLM 摘要擴充空間。

## 高階範圍
1. **素材目錄**：具結構化欄位與全文內容，可加標籤、搜尋、關聯專案或資源。
2. **匯入管線**：建立最小可行的上傳/解析抽象層，方便逐步支援不同檔案類型。
3. **擴充掛點**：分類、子類型、附件、嵌入/重排能力需與現有資源庫一致。

## 資料模型提案

| 資料表 | 用途 | 主要欄位 |
| --- | --- | --- |
| `material_categories` | 樹狀分類（例：武器篇、術法篇、古代歷史篇） | `id`, `parent_id`, `slug`, `name`, `description`, `sort_order` |
| `materials` | 素材主體 | `id`, `category_id`, `title`, `subtitle`, `summary`, `content`, `source`, `source_type`, `imported_from`, `status`（draft/published/archived）, `extra_metadata(JSON)`, `tags`, 時間戳 |
| `material_attachments` | 附件或原檔 | `id`, `material_id`, `filename`, `file_type`, `file_size`, `storage_path`, `checksum` |
| `project_material_links`（未來） | 將素材掛載到小說專案 | `project_id`, `material_id`, `note`, `link_mode` |

`extra_metadata` 會依子類型存放不同欄位，例如：
- 武器：`era`, `material`, `abilities`
- 陣法/術法：`elements`, `requirements`, `effects`
- 歷史：`period`, `region`, `references`

## 初始分類規劃
依目前資料夾與截圖，先建立以下分類：
1. **武器篇** – 名劍、神器、兵器設定
2. **術法篇 / 魔法** – 陣法、道法、魔法相性、結界
3. **宗教與神話** – 仙佛人物、神祇譜系、宗派制度
4. **古代歷史篇** – 朝代制度、服飾、社會風俗、軍事制度
5. **小說描寫素材** – 動作描寫、形容詞庫、人物心理
6. **寫作教學 / 外部指南** – 寫作教程、模塊、語言技巧
7. **PDF / 書籍合集** – EPUB/PDF 參考書（以附件形式保存）

可透過 migration/seed 在資料庫預先建立，方便前端直接讀取。

## API（第一階段）
```
POST   /api/materials/upload        # 上傳檔案 -> 建立素材草稿
GET    /api/materials               # 分頁搜尋 + 分類/標籤篩選
GET    /api/materials/{id}          # 詳細資訊含附件
PATCH  /api/materials/{id}          # 編輯內容 / metadata / 分類
DELETE /api/materials/{id}          # 邏輯刪除 (status=archived)
POST   /api/materials/{id}/publish  # 切換到發布狀態
```

### 後續端點
- `POST /api/materials/{id}/link-project`：建立 `project_material_links`
- `POST /api/materials/{id}/generate-summary`：透過 LLM 產生摘要/標籤
- `POST /api/materials/bulk-import`：對整個資料夾批次導入

## 匯入策略
1. **Phase A（純文字優先）**：處理 `.txt`、`.md`、`.doc`（使用 `python-docx` 解析）；PDF/EPUB 先作為附件保存，待之後 OCR/轉檔。
2. **Phase B（結構化提取）**：針對特定分類撰寫 heuristic 規則（如「名稱：」「描述：」）並寫入 `extra_metadata`。
3. **Phase C（AI Assist）**：無結構時呼叫本地 LLM 產生摘要/標籤，回填到 `summary` 與 `tags`。

## UI/UX 考量
- 新的「素材庫」頁面：左側樹狀分類 + 上方搜尋/標籤，右側為列表或卡片預覽。
- 詳細頁提供全文、附件、快速複製、加入專案等操作。
- 與資源庫整合：可將素材轉為角色/世界觀模板，或在資源庫條目中引用素材說明。

## 擴充掛點
- **分類樹**：支援 3 層，以 `parent_id` / nested set 儲存階層。
- **Metadata Schema Registry**：維護 `{category_slug: {field_name: type}}`，驗證 `extra_metadata`。
- **標籤系統**：目前以 string 陣列儲存，之後可拆 `material_tags` 表便於統計。
- **向量化**：可沿用現有向量服務，另建 `material_vectors`。
- **權限**：目前沿用共用認證（建立/發布限管理員），未來可支援私人素材。

## 後續任務
1. 完成 DB schema 與 ORM。
2. 實作基本 CRUD service + API。
3. 建立前端列表/詳細頁並放入導航。
4. 撰寫匯入工具（如 `python scripts/import_materials.py <folder>`）。
5. 視需要加入分類 heuristics、LLM 摘要、向量搜尋等功能。

文件會隨實作進展更新；未來若有審核流、嵌入搜尋等模組，請直接在此擴充。
