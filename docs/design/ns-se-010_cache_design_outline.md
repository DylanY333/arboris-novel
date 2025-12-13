# Purpose
- 明確提出 cache 的效能目標，降低重複生成與評估的成本；僅優化性能，不改變語義或行為。

# Cache Layers (conceptual only)
- payload-level cache（payload_v3 物件層）
- prompt-assembly cache（prompt blocks 組裝層）
- evaluator-result cache（評估結果層）
- NOTE: 僅列層級與責任範圍，不定任何實作細節、儲存型式或演算法。

# Non-goals / Forbidden (hard bans)
- 不改 schema/slot/naming。
- 不新增 payload 欄位。
- 不改資料流語義。
- 不引入新持久化結構（除非未來另開 Spec/Delta）。

# Invalidation Rules (principles only)
- input identity changes（project/novel/chapter/scene_type）。
- orchestrator_context changes（hits/template candidates）。
- worldbook/character patch version changes。
- evaluator_context version changes。
- NOTE: 僅列原則，不定具體策略、演算法或 TTL/併發處理細節。

# Determinism Guard (required)
- 同輸入 => 同輸出；cache 只能加速，不可改變結果。
- 禁止時間/隨機依賴（timestamp/uuid 等不得成為輸出影響因子）。

# Task Decomposition Hints (not TaskCards)
- 未來若要做 Spec：NS-SE-010（Spec）。
- 未來若要做 Impl：NS-SE-010-Impl（Impl）。
- 本文件僅為設計輪廓，不產生任何任務卡或實作指令。
