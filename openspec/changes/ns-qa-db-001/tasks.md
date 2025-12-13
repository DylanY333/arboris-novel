==============================
## 1. 測試檔案與情境確認

- [x] 1.1 確認 `backend/tests/test_config_db_url.py` 已存在，涵蓋：
  - [x] MySQL URL 正常組合（DB_PROVIDER=mysql, MYSQL_* 正常）。
  - [x] SQLite URL 組合（DB_PROVIDER=sqlite）。
  - [x] DATABASE_URL fallback 行為。
  - [x] MySQL 設定缺失時的錯誤處理（例如缺少 MYSQL_PASSWORD）。

- [x] 1.2 確認 `backend/tests/test_db_init_mysql.py` 已存在，涵蓋：
  - [x] 應用 user 正常連線成功的情境。
  - [x] 密碼錯誤（1045）→ 轉為乾淨 RuntimeError 的情境。
  - [x] DB 不存在（1049）且沒有 admin cred 的情境。
  - [x] DB 不存在 + 提供 admin cred，自動建立後成功連線的情境。

## 2. 開發與維護工作

- [x] 2.1 若測試檔尚未完全對齊實作邏輯（config/init_db 的最新版本），補齊或調整。
- [ ] 2.2 在 `backend/README.md` 或對應開發文件中，新增「DB QA 測試」段落，說明：
  - 這兩個測試檔的用途。
  - 何時應該優先執行（例如修改 DB config/init 之後）。

- [ ] 2.3 （可選）新增一個簡單 smoke test：
  - `backend/tests/test_smoke_app.py`
  - 使用 `httpx.AsyncClient` + 測試 app fixture，打 `/api/health`，確認應用可以啟動且 DB 初始化流程不拋錯。

## 3. CI / 測試執行策略

- [ ] 3.1 在 CI 配置（若存在，例如 GitHub Actions / GitLab CI）中，新增至少一個步驟：
  - `pytest backend/tests/test_config_db_url.py -q`
  - `pytest backend/tests/test_db_init_mysql.py -q`
- [ ] 3.2 若 CI 無法一次跑完整 backend 測試，可先確保上述 DB 測試至少有被單獨執行。

- [ ] 3.3 在 PR 規範或開發流程文檔中加註：
  - 修改 `config.py` 或 `init_db.py` 時，必須至少跑一次：
    - `pytest backend/tests/test_config_db_url.py -q`
    - `pytest backend/tests/test_db_init_mysql.py -q`

## 4. 開發者使用說明

- [ ] 4.1 撰寫「開發者 FAQ」，列出：
  - DB 初始化相關常見錯誤（如 1045 / 1049）的含義。
  - 如何透過這兩個測試快速確認問題出在 config / init 還是外部 MySQL 設定。
- [ ] 4.2 在 ContextInspector / Debug 文檔中加一行短註解：
  - 指出 DB 層已經有對應的 QA 測試，調整 DB 時可以先看這兩個測試檔。==============================
（以下貼入 ChatGPT 上一則訊息提供的 tasks.md 完整內容）
