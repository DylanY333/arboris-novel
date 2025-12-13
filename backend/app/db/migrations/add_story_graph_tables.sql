-- 知識圖譜與角色狀態表結構，兼容 MySQL 8.x

CREATE TABLE IF NOT EXISTS story_graph_nodes (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    project_id CHAR(36) NOT NULL,
    user_id INT NOT NULL,
    node_type VARCHAR(32) NOT NULL,
    name VARCHAR(255) NOT NULL,
    summary TEXT NULL,
    resource_type VARCHAR(32) NULL,
    resource_id BIGINT NULL,
    metadata JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_story_graph_nodes_project FOREIGN KEY (project_id) REFERENCES novel_projects(id) ON DELETE CASCADE,
    CONSTRAINT fk_story_graph_nodes_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_story_graph_nodes_project (project_id),
    INDEX idx_story_graph_nodes_type (project_id, node_type)
);

CREATE TABLE IF NOT EXISTS story_graph_edges (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    project_id CHAR(36) NOT NULL,
    user_id INT NOT NULL,
    source_node_id BIGINT NOT NULL,
    target_node_id BIGINT NOT NULL,
    relation_type VARCHAR(64) NOT NULL,
    weight FLOAT DEFAULT 1.0,
    description TEXT NULL,
    data JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_story_graph_edges_project FOREIGN KEY (project_id) REFERENCES novel_projects(id) ON DELETE CASCADE,
    CONSTRAINT fk_story_graph_edges_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_story_graph_edges_source FOREIGN KEY (source_node_id) REFERENCES story_graph_nodes(id) ON DELETE CASCADE,
    CONSTRAINT fk_story_graph_edges_target FOREIGN KEY (target_node_id) REFERENCES story_graph_nodes(id) ON DELETE CASCADE,
    INDEX idx_story_graph_edges_project (project_id),
    INDEX idx_story_graph_edges_nodes (source_node_id, target_node_id)
);

CREATE TABLE IF NOT EXISTS character_state_snapshots (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    project_id CHAR(36) NOT NULL,
    user_id INT NOT NULL,
    node_id BIGINT NOT NULL,
    chapter_id BIGINT NULL,
    time_marker VARCHAR(255) NULL,
    summary TEXT NULL,
    attributes JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_character_state_snapshots_project FOREIGN KEY (project_id) REFERENCES novel_projects(id) ON DELETE CASCADE,
    CONSTRAINT fk_character_state_snapshots_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_character_state_snapshots_node FOREIGN KEY (node_id) REFERENCES story_graph_nodes(id) ON DELETE CASCADE,
    CONSTRAINT fk_character_state_snapshots_chapter FOREIGN KEY (chapter_id) REFERENCES chapters(id) ON DELETE SET NULL,
    INDEX idx_character_state_snapshots_project (project_id),
    INDEX idx_character_state_snapshots_node (node_id),
    INDEX idx_character_state_snapshots_chapter (chapter_id)
);
