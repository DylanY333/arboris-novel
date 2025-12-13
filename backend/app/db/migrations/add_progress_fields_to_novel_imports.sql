ALTER TABLE novel_imports
    ADD COLUMN progress_percent INTEGER DEFAULT 0,
    ADD COLUMN current_chunk INTEGER DEFAULT 0,
    ADD COLUMN total_chunks INTEGER DEFAULT 0;
