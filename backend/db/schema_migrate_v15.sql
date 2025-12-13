-- v1.5 增量結構：靈感捕捉、改寫、習慣、語音指令

CREATE TABLE IF NOT EXISTS inspiration_captured (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    source_type VARCHAR(64) NOT NULL,
    source_url TEXT NULL,
    raw_text LONGTEXT NULL,
    tags JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_inspiration_user (user_id),
    CONSTRAINT fk_inspiration_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS highlight_nodes (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    inspiration_id BIGINT NULL,
    project_id CHAR(36) NULL,
    chapter_id BIGINT NULL,
    type VARCHAR(64) NOT NULL,
    text LONGTEXT NOT NULL,
    strength DECIMAL(6,3) NULL,
    meta JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_highlight_inspiration (inspiration_id),
    INDEX idx_highlight_project (project_id),
    INDEX idx_highlight_chapter (chapter_id),
    CONSTRAINT fk_highlight_inspiration FOREIGN KEY (inspiration_id) REFERENCES inspiration_captured(id) ON DELETE SET NULL,
    CONSTRAINT fk_highlight_project FOREIGN KEY (project_id) REFERENCES novel_projects(id) ON DELETE SET NULL,
    CONSTRAINT fk_highlight_chapter FOREIGN KEY (chapter_id) REFERENCES chapters(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS scenario_templates (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    inspiration_id BIGINT NOT NULL,
    title VARCHAR(255) NOT NULL,
    summary TEXT NULL,
    roles JSON NULL,
    conflict TEXT NULL,
    meta JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_scenario_inspiration (inspiration_id),
    CONSTRAINT fk_scenario_inspiration FOREIGN KEY (inspiration_id) REFERENCES inspiration_captured(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS rewrite_history (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    project_id CHAR(36) NULL,
    chapter_id BIGINT NULL,
    paragraph_index INT NULL,
    sentence_index INT NULL,
    char_range JSON NULL,
    original_text LONGTEXT NOT NULL,
    suggestions_json JSON NOT NULL,
    chosen_suggestion_id VARCHAR(64) NULL,
    style_hint VARCHAR(64) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_rewrite_user (user_id),
    INDEX idx_rewrite_project (project_id),
    INDEX idx_rewrite_chapter (chapter_id),
    CONSTRAINT fk_rewrite_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_rewrite_project FOREIGN KEY (project_id) REFERENCES novel_projects(id) ON DELETE SET NULL,
    CONSTRAINT fk_rewrite_chapter FOREIGN KEY (chapter_id) REFERENCES chapters(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS rewrite_preferences (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    preference_json JSON NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_rewrite_pref_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS writing_habits (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    metric_date DATE NOT NULL,
    stats_json JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_habit_user_date (user_id, metric_date),
    CONSTRAINT fk_habit_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS monthly_reports (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    month VARCHAR(7) NOT NULL,
    summary_json JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_report_user_month (user_id, month),
    CONSTRAINT fk_report_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS voice_commands (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    transcript LONGTEXT NOT NULL,
    intent_json JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_voice_user (user_id),
    CONSTRAINT fk_voice_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
