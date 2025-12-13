# Chat Assistant 使用指南

Chat Assistant 讓你用自然語言下指令，自動串聯 Token 計量、評估摘要、資源計畫與批次任務。任何地方（Workspace、Writing Desk、Resource Planner…）都能透過頂部的「Chat Assistant」入口或快捷提示跳轉到 `/chat-assistant`。

## 支援意圖

| 意圖 | 範例指令 | 備註 |
| --- | --- | --- |
| Token 成本摘要 (`token_summary`) | `查詢專案 token 成本`、`這章的成本多少？` | 若在 Writing Desk 按下捷徑，會自動帶入專案與章節 |
| 評估摘要 (`evaluation_summary`) | `列出最近的評估摘要`、`上一章評審有什麼問題` | 回傳審稿要點與 patch 建議 |
| 資源計畫 (`resource_plan`) | `幫我生成資源計畫`、`列出本章 cast/場景` | 會呼叫 ResourceBinder 並顯示缺口 |
| 批次任務 (`batch_status`) | `查看批次任務 #12 狀態`、`列出今天的批次` | 讀取 batch job manager 的最新狀態 |

## 快捷參數

任何導航到 `/chat-assistant` 的路由都可以攜帶 Query：

- `project_id=proj_xxx`：預設操作專案
- `chapter_id=12`：鎖定章節
- `message=查詢 token 成本`：預填訊息

Workspace 與 Writing Desk 內建的 CTA 會自動把上述資訊帶到 Chat Assistant，點擊後即可直接發送或修改內容。 Laurate instructions. 
