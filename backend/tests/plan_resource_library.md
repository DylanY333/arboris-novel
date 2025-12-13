# Resource Library & Import 測試草案

## 1. ResourceLibraryService
- `test_create_character_success`: 模擬 user_id=1，payload 內含 name，驗證建立後 `is_public` 預設為 False。
- `test_list_characters_filters`: 準備公共與私有角色，確認 `is_public=True` 僅回傳公共資源。
- `test_update_character_permission`: 使用非擁有者觸發更新，期待 403 例外。
- `test_link_resource_to_project_reference_mode`: 建立引用模式，檢查 `link_mode` 與 `resource_type`。
- `test_unlink_resource_from_project`: 刪除指定 `resource_id`，確認刪除數=1。

## 2. NovelImportService
- `test_upload_without_auto_extract`: 上傳 TXT，確認 `extraction_status='pending'`、內容被儲存。
- `test_upload_with_auto_extract`: 開啟 `auto_extract=True`，mock `extract_novel_elements` 回傳固定 JSON，驗證狀態變為 `completed`。
- `test_trigger_extraction_without_content`: 模擬 `original_content=None`，期望 400 錯誤。
- `test_get_import_permission`: 當非擁有者查詢/觸發拆解時應回傳 403。

## 3. FileProcessorService
- `test_process_txt`: 傳入簡單 bytes，驗證 `file_format='txt'`、內容正確。
- `test_process_large_file_rejected`: 超過 50MB 觸發 400。
- `test_docx_extraction`: 建立臨時 docx，確保文本串接成功。

## 4. NovelExtractionService
- `test_extract_novel_elements_custom_dimension`: mock LLM 回傳 JSON，確認 `custom` 欄位存在。
- `test_extract_characters_prompt_fallback`: 在 prompt 未配置時仍使用預設提示詞。

> 待有 DB/LLM 模擬器後，以上測試可使用 pytest + async fixtures 實作。*** End Patch
