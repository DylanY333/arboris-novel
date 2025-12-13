-- v1.6 增量結構：Prompt 模組、Worldbook、Knowledge Index

CREATE TABLE IF NOT EXISTS prompt_modules (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    module_id VARCHAR(128) NOT NULL,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(64) NULL,
    sub_category VARCHAR(64) NULL,
    tags JSON NULL,
    inputs JSON NULL,
    prompt LONGTEXT NULL,
    style VARCHAR(128) NULL,
    examples JSON NULL,
    version VARCHAR(32) NULL,
    lang VARCHAR(16) NULL,
    source VARCHAR(128) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_prompt_module_module_id (module_id)
);

CREATE TABLE IF NOT EXISTS worldbook_entities (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    project_id CHAR(36) NULL,
    entity_type VARCHAR(64) NOT NULL,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) NULL,
    summary TEXT NULL,
    data JSON NULL,
    tags JSON NULL,
    source VARCHAR(128) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_worldbook_project (project_id),
    INDEX idx_worldbook_type (entity_type),
    INDEX idx_worldbook_slug (slug),
    CONSTRAINT fk_worldbook_project FOREIGN KEY (project_id) REFERENCES novel_projects(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS knowledge_index (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    source_path VARCHAR(1024) NOT NULL,
    category VARCHAR(64) NULL,
    sub_category VARCHAR(64) NULL,
    tags JSON NULL,
    hash VARCHAR(128) NULL,
    summary LONGTEXT NULL,
    metadata_json JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_knowledge_source_hash (source_path, hash),
    INDEX idx_knowledge_category (category),
    INDEX idx_knowledge_sub_category (sub_category),
    INDEX idx_knowledge_hash (hash)
);
