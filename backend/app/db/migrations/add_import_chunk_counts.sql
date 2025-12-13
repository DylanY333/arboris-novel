ALTER TABLE novel_imports
    ADD COLUMN new_chunk_count INTEGER DEFAULT 0,
    ADD COLUMN cached_chunk_count INTEGER DEFAULT 0;
