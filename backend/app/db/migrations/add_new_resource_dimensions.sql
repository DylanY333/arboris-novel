CREATE TABLE IF NOT EXISTS global_events (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    user_id INT NOT NULL,
    is_public TINYINT(1) DEFAULT 0,
    name VARCHAR(255) NOT NULL,
    summary TEXT NULL,
    time_hint VARCHAR(255) NULL,
    location VARCHAR(255) NULL,
    participants JSON NULL,
    impact TEXT NULL,
    notes TEXT NULL,
    tags JSON NULL,
    source VARCHAR(50) DEFAULT 'manual',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_global_events_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_global_events_owner_visibility ON global_events (user_id, is_public);
CREATE INDEX IF NOT EXISTS idx_global_events_updated_at ON global_events (updated_at);

CREATE TABLE IF NOT EXISTS global_organizations (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    user_id INT NOT NULL,
    is_public TINYINT(1) DEFAULT 0,
    name VARCHAR(255) NOT NULL,
    org_type VARCHAR(120) NULL,
    influence TEXT NULL,
    leaders JSON NULL,
    goals TEXT NULL,
    description TEXT NULL,
    headquarters VARCHAR(255) NULL,
    tags JSON NULL,
    source VARCHAR(50) DEFAULT 'manual',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_global_organizations_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_global_organizations_owner_visibility ON global_organizations (user_id, is_public);
CREATE INDEX IF NOT EXISTS idx_global_organizations_updated_at ON global_organizations (updated_at);

CREATE TABLE IF NOT EXISTS global_artifacts (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    user_id INT NOT NULL,
    is_public TINYINT(1) DEFAULT 0,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(120) NULL,
    abilities TEXT NULL,
    limitations TEXT NULL,
    origin TEXT NULL,
    description TEXT NULL,
    tags JSON NULL,
    source VARCHAR(50) DEFAULT 'manual',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_global_artifacts_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_global_artifacts_owner_visibility ON global_artifacts (user_id, is_public);
CREATE INDEX IF NOT EXISTS idx_global_artifacts_updated_at ON global_artifacts (updated_at);
