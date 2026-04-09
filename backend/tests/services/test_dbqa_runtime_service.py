from __future__ import annotations

from types import SimpleNamespace

import pytest

from app.qa.db_health_matrix import HealthEntry
from app.services import dbqa_runtime_service as dbqa_runtime_service_module
from app.services.dbqa_runtime_service import DBQARuntimeService


@pytest.mark.asyncio
async def test_dbqa_runtime_service_builds_health_matrix(monkeypatch):
    captured = {}

    def fake_run_health_matrix(config):
        captured["providers"] = [(row.provider, row.enabled, row.url) for row in config.providers]
        return [
            HealthEntry(
                provider="sqlite",
                connectivity_status="OK",
                schema_status="OK",
                migration_status="WARN",
                config_status="WARN",
                overall_health="WARN",
                details={"connectivity": {"message": "Connected successfully"}},
            ),
            HealthEntry(
                provider="mysql",
                connectivity_status="N/A",
                schema_status="N/A",
                migration_status="N/A",
                config_status="N/A",
                overall_health="N/A",
                details={"reason": "provider not enabled"},
            ),
        ]

    monkeypatch.setattr(dbqa_runtime_service_module, "run_health_matrix", fake_run_health_matrix)

    service = DBQARuntimeService(
        config=SimpleNamespace(
            db_provider="sqlite",
            sqlalchemy_database_uri="sqlite+aiosqlite:///:memory:",
        )
    )
    payload = await service.get_health_matrix()

    assert payload.active_provider == "sqlite"
    assert payload.enabled_providers == ["sqlite"]
    assert payload.providers[0].provider == "sqlite"
    assert payload.providers[0].overall_health == "WARN"
    assert payload.providers[1].provider == "mysql"
    assert payload.providers[1].overall_health == "N/A"
    assert captured["providers"][0][0] == "sqlite"
    assert captured["providers"][0][1] is True

@pytest.mark.asyncio
async def test_dbqa_runtime_service_returns_provider_entry(monkeypatch):
    def fake_run_health_matrix(config):
        return [
            HealthEntry(
                provider="sqlite",
                connectivity_status="OK",
                schema_status="OK",
                migration_status="WARN",
                config_status="WARN",
                overall_health="WARN",
                details={"connectivity": {"message": "Connected successfully"}},
            ),
            HealthEntry(
                provider="mysql",
                connectivity_status="N/A",
                schema_status="N/A",
                migration_status="N/A",
                config_status="N/A",
                overall_health="N/A",
                details={"reason": "provider not enabled"},
            ),
        ]

    monkeypatch.setattr(dbqa_runtime_service_module, "run_health_matrix", fake_run_health_matrix)

    service = DBQARuntimeService(
        config=SimpleNamespace(
            db_provider="sqlite",
            sqlalchemy_database_uri="sqlite+aiosqlite:///:memory:",
        )
    )

    sqlite_entry = await service.get_provider_health("sqlite")

    assert sqlite_entry.provider == "sqlite"
    assert sqlite_entry.overall_health == "WARN"
