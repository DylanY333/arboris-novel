import app.qa.db_health_matrix as health_matrix
from app.qa.db_health_matrix import HealthMatrixConfig, ProviderTarget, run_health_matrix


class _DummyEngine:
    async def dispose(self):
        return None


def _make_config(enable_sqlite: bool = True, enable_mysql: bool = False) -> HealthMatrixConfig:
    providers = [
        ProviderTarget(
            provider="sqlite",
            enabled=enable_sqlite,
            url="sqlite+aiosqlite:///:memory:",
            engine=_DummyEngine(),
        ),
        ProviderTarget(provider="mysql", enabled=enable_mysql, url="mysql://unused"),
    ]
    return HealthMatrixConfig(providers=providers)


def _patch_checks(monkeypatch, connectivity, schema, migration, config) -> None:
    monkeypatch.setattr(health_matrix, "_check_connectivity", connectivity)
    monkeypatch.setattr(health_matrix, "_check_schema", schema)
    monkeypatch.setattr(health_matrix, "_check_migration", migration)
    monkeypatch.setattr(health_matrix, "_check_config", config)


def test_health_matrix_all_ok(monkeypatch):
    async def ok_connectivity(_engine):
        return "OK", {"note": "connected"}

    async def ok_schema(_engine, _metadata):
        return "OK", {"missing_tables": [], "unexpected_tables": []}

    async def ok_migration(_engine, _expected):
        return "OK", {"expected": "head", "observed": "head"}

    async def ok_config(_engine, _provider, _expected_config):
        return "OK", {"observed": {"charset": "utf8mb4"}}

    _patch_checks(monkeypatch, ok_connectivity, ok_schema, ok_migration, ok_config)
    matrix = run_health_matrix(_make_config())

    assert len(matrix) == 2
    sqlite_entry = matrix[0]
    assert sqlite_entry.provider == "sqlite"
    assert sqlite_entry.connectivity_status == "OK"
    assert sqlite_entry.schema_status == "OK"
    assert sqlite_entry.migration_status == "OK"
    assert sqlite_entry.config_status == "OK"
    assert sqlite_entry.overall_health == "OK"
    assert sqlite_entry.details["connectivity"]["note"] == "connected"

    mysql_entry = matrix[1]
    assert mysql_entry.provider == "mysql"
    assert mysql_entry.overall_health == "N/A"


def test_health_matrix_schema_failure(monkeypatch):
    async def ok_connectivity(_engine):
        return "OK", {}

    async def fail_schema(_engine, _metadata):
        return "FAIL", {"missing_tables": ["users"], "unexpected_tables": []}

    async def ok_migration(_engine, _expected):
        return "OK", {}

    async def ok_config(_engine, _provider, _expected_config):
        return "OK", {}

    _patch_checks(monkeypatch, ok_connectivity, fail_schema, ok_migration, ok_config)
    matrix = run_health_matrix(_make_config())

    sqlite_entry = matrix[0]
    assert sqlite_entry.schema_status == "FAIL"
    assert sqlite_entry.overall_health == "FAIL"
    assert "users" in sqlite_entry.details["schema"]["missing_tables"]


def test_health_matrix_migration_failure(monkeypatch):
    async def ok_connectivity(_engine):
        return "OK", {}

    async def ok_schema(_engine, _metadata):
        return "OK", {}

    async def fail_migration(_engine, _expected):
        return "FAIL", {"expected": "head", "observed": "base"}

    async def ok_config(_engine, _provider, _expected_config):
        return "OK", {}

    _patch_checks(monkeypatch, ok_connectivity, ok_schema, fail_migration, ok_config)
    matrix = run_health_matrix(_make_config())

    sqlite_entry = matrix[0]
    assert sqlite_entry.migration_status == "FAIL"
    assert sqlite_entry.overall_health == "FAIL"
    assert sqlite_entry.details["migration"]["expected"] == "head"


def test_health_matrix_connectivity_failure(monkeypatch):
    async def fail_connectivity(_engine):
        return "FAIL", {"error": "ConnectionError"}

    async def ok_schema(_engine, _metadata):
        return "OK", {}

    async def ok_migration(_engine, _expected):
        return "OK", {}

    async def ok_config(_engine, _provider, _expected_config):
        return "OK", {}

    _patch_checks(monkeypatch, fail_connectivity, ok_schema, ok_migration, ok_config)
    matrix = run_health_matrix(_make_config())

    sqlite_entry = matrix[0]
    assert sqlite_entry.connectivity_status == "FAIL"
    assert sqlite_entry.schema_status == "N/A"
    assert sqlite_entry.migration_status == "N/A"
    assert sqlite_entry.config_status == "N/A"
    assert sqlite_entry.overall_health == "FAIL"
