# Delta for QA Spec（DB Init & Config）

## ADDED Requirements

### Requirement: DB URL Generation MUST be Deterministic and Tested

The system MUST generate the SQLAlchemy database URI in a deterministic manner, with explicit test coverage.

#### Scenario: MySQL URL via DB_PROVIDER + MYSQL_*
- GIVEN `DB_PROVIDER=mysql` and environment variables:
  - `MYSQL_HOST`
  - `MYSQL_PORT`
  - `MYSQL_DATABASE`
  - `MYSQL_USER`
  - `MYSQL_PASSWORD`
- WHEN the settings object builds `sqlalchemy_database_uri`
- THEN the resulting URI SHALL:
  - use the `mysql+asyncmy://` dialect
  - embed the provided `MYSQL_*` values
- AND this behavior MUST be covered by `backend/tests/test_config_db_url.py`.

#### Scenario: SQLite URL via DB_PROVIDER=sqlite
- GIVEN `DB_PROVIDER=sqlite`
- WHEN `sqlalchemy_database_uri` is built
- THEN the resulting URI SHALL use the expected sqlite dialect (e.g. `sqlite+aiosqlite://`)
- AND this behavior MUST be covered by `backend/tests/test_config_db_url.py`.

#### Scenario: DATABASE_URL Fallback
- GIVEN `DB_PROVIDER` is neither `mysql` nor `sqlite`
- AND `DATABASE_URL` is provided
- WHEN `sqlalchemy_database_uri` is built
- THEN the settings class SHALL normalize and return the `DATABASE_URL` value
- AND this behavior MUST be covered by `backend/tests/test_config_db_url.py`.

#### Scenario: Missing Required MySQL Settings
- GIVEN `DB_PROVIDER=mysql`
- AND one or more of `MYSQL_HOST / MYSQL_DATABASE / MYSQL_USER / MYSQL_PASSWORD` is missing or empty
- AND `DATABASE_URL` is not provided
- WHEN `sqlalchemy_database_uri` is built
- THEN the system SHALL raise a clear error indicating missing MySQL configuration
- AND this behavior MUST be covered by `backend/tests/test_config_db_url.py`.

---

### Requirement: MySQL Init Flow MUST Handle 1045/1049 Explicitly

The MySQL database initialization flow MUST treat authentication errors and missing-database errors differently, and these flows MUST be covered by automated tests.

#### Scenario: Application User Can Connect to Database
- GIVEN valid MySQL env (`MYSQL_HOST=db`, `MYSQL_DATABASE=arboris`, `MYSQL_USER=arboris`, `MYSQL_PASSWORD=...`)
- AND the target database already exists
- WHEN `_ensure_database_exists()` is invoked
- THEN it SHALL:
  - successfully verify the connection via `_verify_mysql_connection`
  - NOT attempt to create the database
- AND this behavior MUST be covered by `backend/tests/test_db_init_mysql.py`.

#### Scenario: Authentication Fails (1045)
- GIVEN MySQL rejects the application user with error 1045 (Access denied)
- WHEN `_ensure_database_exists()` is invoked
- THEN it SHALL:
  - translate the error into a clean RuntimeError (or equivalent) with a short, human-readable message about authentication failure
  - NOT attempt to create the database
- AND this behavior MUST be covered by `backend/tests/test_db_init_mysql.py`.

#### Scenario: Database Missing (1049) Without Admin Credentials
- GIVEN the MySQL server is reachable
- AND the specified database does not exist (1049)
- AND no `MYSQL_ADMIN_USER` / `MYSQL_ADMIN_PASSWORD` are provided
- WHEN `_ensure_database_exists()` is invoked
- THEN it SHALL:
  - NOT attempt to auto-create the database
  - raise a clear error instructing the operator to create the DB or provide admin credentials
- AND this behavior MUST be covered by `backend/tests/test_db_init_mysql.py`.

#### Scenario: Database Missing (1049) With Admin Credentials
- GIVEN the MySQL server is reachable
- AND the specified database does not exist (1049)
- AND valid `MYSQL_ADMIN_USER` / `MYSQL_ADMIN_PASSWORD` are provided
- WHEN `_ensure_database_exists()` is invoked
- THEN it SHALL:
  - connect using the admin credentials
  - issue a `CREATE DATABASE IF NOT EXISTS` statement
  - verify the application user can connect to the newly created database
- AND this behavior MUST be covered by `backend/tests/test_db_init_mysql.py`.

---

## REMOVED Requirements

_None._==============================
（以下貼入 ChatGPT 上一則訊息提供的 spec.md 完整內容）

==============================
