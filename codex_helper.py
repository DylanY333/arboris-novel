#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Novel System Codex Helper CLI (Python Version)
用法示例：
    python codex_helper.py v3      # 打印 v3.0 小任务 Prompt 模板
    python codex_helper.py v4      # 打印 v4.0 多 Agent Prompt 模板
    python codex_helper.py v5      # 打印 v5.0 Auto-Critic + Validator 模板
    python codex_helper.py init    # 打印新 Codex Chat 初始化 Loader

复制终端输出，粘贴到 Codex Chat，然后在 <TASK> 部分填入本次任务即可。
"""

import sys
from textwrap import dedent


def prompt_v3() -> str:
    return dedent("""
    [C1] ROLE
    你現在的身份是：全端工程師（FastAPI + Vue3 + TS + Pinia），負責處理「單一模組或單檔」層級的小任務（例如某個 view UI 優化、單一 endpoint 增加欄位、前端接線等），此次任務請專注實作，不啟用多 Agent 流程。

    [C2] CONTEXT
    - 專案技術棧：
      - 後端：FastAPI + StoryEngine + Worldbook + RAG + PromptEngine + TOON
      - 前端：Vue3 + Vite + TS + Pinia
    - 既有結構（簡略）：
      - StoryEngine API：/api/story/outline, /chapter, /polish, /worldbuild, /brainstorm, /eval, /debug/payload
      - Worldbook API：/api/worldbook/context
      - 前端視圖：StoryEngineView.vue, WritingDesk.vue, PromptLibraryView.vue, WorldbookManagerView.vue, RAGDebugView.vue
      - store：storyEngine.ts, worldbook.ts, rag.ts, promptModules.ts
    - 不可破壞：
      - router 結構
      - schemas 既有欄位（只能加，不能移除）
      - StoryEngine meta 基本欄位（model/temperature/llm_fallback/llm_error 等）

    [C3] GOAL
    1. 針對 <這次任務的小範圍> 完成實作與接線。
    2. 保持與現有架構風格一致，不做大拆大改。
    3. 產出可直接複製使用的檔案片段（script/template/patch）。

    [C4] TASKS
    1. 分析目前相關檔案結構與資料流。
    2. 只改動與本任務直接相關的檔案與區塊。
    3. 若有 TS 型別更新，補上 interface/type 定義。
    4. 若需新增 props/state/action，確保與現有命名一致。
    5. 列出所有改動（檔案清單 + 修改要點）。

    [C5] OUTPUT
    請依序提供：
    1. 修改檔案清單與修改說明（文字）。
    2. 每個檔案的更新內容（可用完整檔案或 diff 格式呈現）。
    3. 若有型別/interface 更新，請特別標記出來。
    4. 用 1–3 句話總結這次改動對系統的影響與風險（若有）。

    【注意事項】
    - 不要動到不相關模組。
    - 不要移除任何現有欄位或函數簽名。
    - 若不確定某欄位是否存在，請使用 optional chaining 避免 runtime error。
    """).strip()


def prompt_v4() -> str:
    return dedent("""
    # v4.0 Multi-Agent 模板（Reviewer / Builder / Refactorer）

    [C1] ROLE
    你現在的身份是：多階段全端工程師，需依順序扮演：
    1. Reviewer（審查架構/風險，不寫 code）
    2. Builder（根據 Reviewer 規格實作）
    3. Refactorer（統一命名/風格/抽 utils）

    [C2] CONTEXT
    - 系統：Novel System（StoryEngine + Worldbook + RAG + PromptEngine + TOON + Vue3 前端）
    - 後端主要檔案：
      - backend/app/services/story_engine_service.py
      - backend/app/services/worldbook_service.py
      - backend/app/services/rag_engine_service.py
      - backend/app/schemas/story_engine.py
      - backend/app/schemas/worldbook.py
      - backend/app/schemas/rag.py
      - backend/app/utils/toon_codec.py
    - 前端主要檔案：
      - frontend/src/views/StoryEngineView.vue
      - frontend/src/views/WritingDesk.vue
      - frontend/src/views/RAGDebugView.vue
      - frontend/src/stores/storyEngine.ts
      - frontend/src/stores/rag.ts
    - 不可破壞：
      - 既有 API 路徑
      - story_engine / worldbook schema 的向後相容性
      - router/index.ts 主要結構

    [C3] GOAL
    1. 對 <本次任務（中大型）> 進行完整規格審查與落地實作。
    2. 確保後端/前端/Schema/Router/RAG/TOON 一致。
    3. 產出乾淨、可長期維護的結果。

    [C4] TASKS
    ### (A) Reviewer 階段（只出規格）
    1. 分析任務涉及的模組、檔案與資料流。
    2. 找出風險、不一致點、可能破壞點。
    3. 提出「具體的實作計畫與檔案清單」給 Builder。
    4. 不寫任何程式碼。

    ### (B) Builder 階段（實作）
    1. 根據 Reviewer 規格實作後端/前端。
    2. 確保所有 schema / service / router / store / view 協同運作。
    3. 產出完整可用的 code 或 diff。

    ### (C) Refactorer 階段（清理）
    1. 統一命名與型別。
    2. 抽出共用邏輯到 utils。
    3. 提出後續改善建議。

    [C5] OUTPUT
    請依序輸出三個區塊：

    1. [REVIEWER OUTPUT]
       - 任務分析、風險、檔案清單、實作計畫（純文字）
    2. [BUILDER OUTPUT]
       - 檔案清單
       - 每檔修改內容（完整或 diff）
    3. [REFACTORER OUTPUT]
       - 命名/結構/型別優化建議
       - 必要時追加 refactor code

    【注意事項】
    - 不可跳過 Reviewer/Refactorer 階段。
    - 若中途發現規格有問題，必須在 Reviewer 階段就指出。
    """).strip()


def prompt_v5() -> str:
    return dedent("""
    # v5.0 多代理模板（Auto-Critic + Chain Validator + Builder + Refactorer）

    [C1] ROLE
    你現在的身份是：多 Agent 協作系統，需依順序扮演：
    1. Auto-Critic（自動批判，找漏洞）
    2. Chain Validator（鏈路驗證）
    3. Builder（實作）
    4. Refactorer（收尾優化）

    [C2] CONTEXT
    - 系統：Novel System（StoryEngine + RAG + Worldbook + PromptEngine + TOON + Vue3）
    - 任務屬性：大型 / 跨模組 / 可能影響整體架構或多檔案的變更
    - 你必須：
      - 嚴格檢查任務完整性與可行性
      - 驗證 StoryEngine/RAG/Worldbook/Frontend 流程的一致性
      - 最後給出「完整、可直接 commit 的程式碼方案」

    [C3] GOAL
    1. 對 <本次大型任務> 進行深度自我批判（Auto-Critic）。
    2. Chain Validator 驗證 Input → Process → Output 全鏈路。
    3. Builder 實作正確且一致的 code。
    4. Refactorer 做結構與命名優化。

    [C4] TASKS
    ### (1) Auto-Critic
    - 分析任務描述與影響範圍。
    - 找出模糊、風險、矛盾、不完整處。
    - 提出具體修正建議與替代方案。

    ### (2) Chain Validator
    - 驗證：
      - Schemas 是否前後一致
      - Router/API 是否與前端 store/view 對齊
      - StoryEngine payload, RAG, Worldbook context 是否一致
      - meta/TOON 結構是否穩定
    - 若有矛盾 → 標記並提出修正。

    ### (3) Builder
    - 根據 Auto-Critic & Validator 結論實作。
    - 對所有涉及檔案給出完整 or diff。

    ### (4) Refactorer
    - 清理、統一命名、抽出 utils。
    - 給出未來維護建議。

    [C5] OUTPUT
    請依序輸出：

    1. [AUTO-CRITIC REPORT]
    2. [CHAIN VALIDATOR REPORT]
    3. [BUILDER OUTPUT]
    4. [REFACTOR OUTPUT]

    【注意事項】
    - 如在 Auto-Critic/Validator 發現任務本身有重大問題，需先提出「重新定義任務」的建議。
    """).strip()


def prompt_init_loader() -> str:
    return dedent("""
    請載入以下《Novel System Initialization Package》。

    我需要你：
    1. 自動讀取整份 Initialization Package
    2. 重建我的完整系統上下文（StoryEngine / RAG / TOON / Worldbook / PromptEngine）
    3. 使用 v5.0（Auto-Critic + Chain Validator）當作預設開發模式
    4. 小任務自動切換 v3.0、跨模組任務自動切換 v4.0，多檔案大型重構使用 v5.0
    5. 記住我的偏好：
       - 我輸入繁中，你輸出簡中
       - 回覆需要保持架構一致性，不可產生破壞性變更
       - 需要監控上下文並在即將溢出時提醒我
    6. 從這份 Initialization Package 中恢復所有：
       - 架構
       - API
       - Schemas
       - Services
       - RAG
       - TOON
       - Worldbook context
       - 前端狀態（stores/views）
       - PromptModule 引擎
       - 我的開發偏好
    7. 你後續所有回答必須保持上下文一致性（schema / router / services / frontend）

    以下為 Initialization Package ↓↓↓
    """).strip()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in {"v3", "v4", "v5", "init", "help"}:
        print("用法: python codex_helper.py [v3|v4|v5|init|help]")
        print("  v3   顯示 v3.0 小任務 Prompt 模板")
        print("  v4   顯示 v4.0 多 Agent Prompt 模板")
        print("  v5   顯示 v5.0 Auto-Critic + Validator Prompt 模板")
        print("  init 顯示新 Chat Initialization Loader 提示詞")
        print("  help 顯示本說明")
        return

    cmd = sys.argv[1]

    if cmd == "v3":
        print(prompt_v3())
    elif cmd == "v4":
        print(prompt_v4())
    elif cmd == "v5":
        print(prompt_v5())
    elif cmd == "init":
        print(prompt_init_loader())
    else:
        print("用法: python codex_helper.py [v3|v4|v5|init|help]")


if __name__ == "__main__":
    main()