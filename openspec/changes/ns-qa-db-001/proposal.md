==============================
# Proposal: NS-QA-DB-001｜DB Init & Config QA Harness v1

## 背景 Background

近期我們對 Novel System 的資料庫初始化流程做了幾項關鍵改動：

- `backend/app/core/config.py`  
  - DB URL 組合改為優先使用 `DB_PROVIDER + MYSQL_*`，`DATABASE_URL` 僅作為 fallback。
  - 新增 `MYSQL_ADMIN_USER / MYSQL_ADMIN_PASSWORD`，用來控制是否允許自動建立資料庫。

- `backend/app/db/init_db.py`  
  - `_ensure_database_exists()` 不再假設有 root 權限。
  - 對 MySQL：
    - 先用應用程式 user（MYSQL_USER）嘗試連接指定 DB，將 `1045`（認證錯誤）與 `1049`（DB 不存在）分開處理。
    - 只有在設定了 `MYSQL_ADMIN_USER / MYSQL_ADMIN_PASSWORD` 時，才使用 admin 資訊執行 `CREATE DATABASE IF NOT EXISTS`。
    - 再次驗證應用 user 能否連上 DB。

- 新增 pytest 測試：
  - `backend/tests/test_config_db_url.py`
  - `backend/tests/test_db_init_mysql.py`

這些改動讓 DB 初始化邏輯更安全、更符合現在 docker-compose 的實際配置，但也引入了新的行為分支。  
為避免未來修改 config/init_db 時出現回歸問題，我們需要一個「明確記錄在 Spec 中」的 QA 套件（harness）。

## 目標 Objectives

1. 將 DB URL 組合和 MySQL 初始化行為以 OpenSpec 方式固定下來，並附帶對應的測試檔案與情境。
2. 確保未來任何修改 `config.py` / `init_db.py` 時，都會透過 pytest 自動驗證：
   - MySQL URL 組合正確。
   - 初始化流程對 `1045 / 1049` 的處理遵循既定規則。
   - 不會再出現「因為 root 假設錯誤而讓整個應用在 startup 直接崩潰」。

3. 將 DB 測試納入 backend 測試計畫與 CI（即使現階段 CI 尚未完全打通，也要在 Spec 中明確要求）。

## 範圍 In Scope

- DB URL 組合與初始化流程的 QA 行為（config/init_db + 對應測試）。
- 新增/維護：
  - `backend/tests/test_config_db_url.py`
  - `backend/tests/test_db_init_mysql.py`
- 將 DB 測試加入「最低必跑測試清單」（例如 backend full suite 或單獨 job）。

## 不在範圍 Out of Scope

- 不修改 RAG / StoryEngine / Author RAG Orchestrator 行為，只是確保其依賴的 DB 層穩固。
- 不引入新的 DB provider（仍然只涵蓋 MySQL + SQLite）。
- 不設計完整 CI pipeline（只規範 CI 至少要跑這兩個測試檔）。

## 成功條件 Success Criteria

- 在 OpenSpec 的 QA spec 中，清楚定義：
  - DB URL 組合的行為與錯誤處理要求。
  - MySQL 初始化流程在不同錯誤情境下的預期行為。
  - 對應的 pytest 測試檔案名稱與關鍵測試情境。
- 實際測試檔存在並可成功執行：
  - `pytest backend/tests/test_config_db_url.py -q`
  - `pytest backend/tests/test_db_init_mysql.py -q`
- 文檔（此 proposal + specs delta）明確要求：
  - 未來對 DB config/init 的變更必須保持這兩個測試綠。
  - CI 或本地最低驗證流程必須包含這兩個測試。==============================
# Proposal: NS-QA-DB-001｜DB Init & Config QA Harness v1
（以下貼入 ChatGPT 上一則訊息提供的 proposal.md 完整內容）
