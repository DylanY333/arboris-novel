from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_import_flow_with_external_models(db_session, external_model_config, apply_model_config):
    """
    TODO: 建立外部模型導入流程測試。

    需包含：
    - 套用外部 provider 設定與假 API key。
    - mock 外部 LLM / 嵌入 API 回應（成功、超時、速率限制）。
    - 驗證導入結果及錯誤處理行為。
    """
    apply_model_config(external_model_config)
    pytest.skip("尚未實作外部模型導入流程整合測試")
