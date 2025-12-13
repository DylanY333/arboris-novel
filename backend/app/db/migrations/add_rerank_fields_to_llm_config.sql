-- 添加重排序配置字段
ALTER TABLE llm_configs
    ADD COLUMN rerank_provider TEXT;

ALTER TABLE llm_configs
    ADD COLUMN rerank_model TEXT;
