-- 为用户自定义 LLM 配置表添加嵌入模型相关字段
ALTER TABLE llm_configs ADD COLUMN embedding_provider TEXT;
ALTER TABLE llm_configs ADD COLUMN embedding_base_url TEXT;
ALTER TABLE llm_configs ADD COLUMN embedding_api_key TEXT;
ALTER TABLE llm_configs ADD COLUMN embedding_model TEXT;
