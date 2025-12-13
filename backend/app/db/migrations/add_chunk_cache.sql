CREATE TABLE IF NOT EXISTS chunk_extraction_cache (
    chunk_hash TEXT NOT NULL,
    dimension TEXT NOT NULL,
    result JSON NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (chunk_hash, dimension)
);

CREATE TRIGGER IF NOT EXISTS trg_chunk_cache_updated
AFTER UPDATE ON chunk_extraction_cache
FOR EACH ROW
BEGIN
    UPDATE chunk_extraction_cache
    SET updated_at = CURRENT_TIMESTAMP
    WHERE rowid = NEW.rowid;
END;
