==============================
# Design Notes: NS-QA-DB-001｜DB Init & Config QA Harness v1

## Overview

This change formalizes the behavior of:

- `backend/app/core/config.py` → how `sqlalchemy_database_uri` is built.
- `backend/app/db/init_db.py` → how MySQL init and error handling are performed.
- `backend/tests/test_config_db_url.py` / `backend/tests/test_db_init_mysql.py` → regression coverage for the above.

The key design choices are:

1. DB URL generation:
   - MySQL: prefer `DB_PROVIDER + MYSQL_*` over `DATABASE_URL`.
   - SQLite: use an explicit sqlite dialect.
   - Undefined providers: fall back to `DATABASE_URL` when provided.

2. MySQL init behavior:
   - Distinguish between:
     - Authentication errors (1045).
     - Missing database (1049).
   - Do not assume root access is always available.
   - Gate auto-creation of databases behind explicit admin credentials (`MYSQL_ADMIN_USER`, `MYSQL_ADMIN_PASSWORD`).

3. Testing strategy:
   - Use pytest + monkeypatch/mocks to avoid connecting to any real DB.
   - Keep tests focused on:
     - URL assembly logic.
     - Branch behavior in `_ensure_database_exists()` and related helpers.

These design decisions ensure that DB config changes can be made safely, with clear expectations and fast feedback via automated tests.==============================
