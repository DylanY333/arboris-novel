CREATE TABLE IF NOT EXISTS prompt_versions (
    prompt_id INTEGER NOT NULL,
    version INTEGER NOT NULL,
    title VARCHAR(255),
    content TEXT NOT NULL,
    tags VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    PRIMARY KEY (prompt_id, version),
    FOREIGN KEY(prompt_id) REFERENCES prompts(id) ON DELETE CASCADE
);
