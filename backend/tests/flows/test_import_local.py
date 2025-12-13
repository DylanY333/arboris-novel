from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_import_flow_with_local_models(db_session, local_model_config, apply_model_config):
    """
    TODO: 建立實際的導入流程測試。

    預期步驟：
    1. 套用本地模型環境設定。
    2. 模擬文件上傳與拆解流程（可 mock NovelExtractionService 的 LLM 呼叫）。
    3. 驗證 novel_imports / global_characters / global_world_settings 產生正確資料。
    4. 檢查向量與專案關聯。
    """
    apply_model_config(local_model_config)
    pytest.skip("尚未實作本地模型導入流程整合測試")
