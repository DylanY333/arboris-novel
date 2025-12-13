-- 资源库与导入相关的新表结构，兼容 MySQL 8.x

CREATE TABLE IF NOT EXISTS global_characters (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    is_public TINYINT(1) DEFAULT 0,
    name VARCHAR(255) NOT NULL,
    identity VARCHAR(255) NULL,
    personality TEXT NULL,
    goals TEXT NULL,
    abilities TEXT NULL,
    background_story LONGTEXT NULL,
    appearance TEXT NULL,
    tags JSON NULL,
    source VARCHAR(50) DEFAULT 'manual',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_global_characters_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_global_characters_owner_visibility (user_id, is_public),
    INDEX idx_global_characters_updated_at (updated_at)
);

CREATE TABLE IF NOT EXISTS global_world_settings (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    is_public TINYINT(1) DEFAULT 0,
    name VARCHAR(255) NOT NULL,
    description LONGTEXT NULL,
    core_rules LONGTEXT NULL,
    key_locations JSON NULL,
    factions JSON NULL,
    technology_level VARCHAR(100) NULL,
    magic_system LONGTEXT NULL,
    tags JSON NULL,
    source VARCHAR(50) DEFAULT 'manual',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_global_world_settings_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_global_world_settings_owner_visibility (user_id, is_public),
    INDEX idx_global_world_settings_updated_at (updated_at)
);

CREATE TABLE IF NOT EXISTS project_resource_links (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    project_id CHAR(36) NOT NULL,
    resource_type VARCHAR(20) NOT NULL,
    resource_id BIGINT NOT NULL,
    link_mode VARCHAR(20) DEFAULT 'reference',
    local_data JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_project_resource_links_project FOREIGN KEY (project_id) REFERENCES novel_projects(id) ON DELETE CASCADE,
    UNIQUE KEY uq_project_resource_link (project_id, resource_type, resource_id),
    INDEX idx_project_resource_links_project (project_id)
);

CREATE TABLE IF NOT EXISTS novel_imports (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    project_id CHAR(36) NULL,
    filename VARCHAR(255) NOT NULL,
    file_size BIGINT NOT NULL,
    file_format VARCHAR(20) NOT NULL,
    original_content LONGTEXT NULL,
    extraction_status VARCHAR(20) DEFAULT 'pending',
    extraction_result JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_novel_imports_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_novel_imports_project FOREIGN KEY (project_id) REFERENCES novel_projects(id) ON DELETE SET NULL,
    INDEX idx_novel_imports_user (user_id),
    INDEX idx_novel_imports_project (project_id)
);
