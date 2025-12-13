from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any, Iterable, Literal, Sequence

from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import Settings
from app.db.base import Base

# Ensure all models are imported so Base.metadata is populated for schema checks.
import app.models  # noqa: F401  pylint: disable=unused-import

HealthStatus = Literal["OK", "WARN", "FAIL", "N/A"]


@dataclass
class ProviderTarget:
    """Input configuration for a single provider row."""

    provider: str
    enabled: bool
    url: str | None = None
    expected_metadata: Any | None = Base.metadata
    expected_migration_version: str | None = None
    expected_config: dict[str, Any] | None = None
    engine: AsyncEngine | None = None

    @property
    def is_sqlite(self) -> bool:
        return (self.url or "").startswith("sqlite")


@dataclass
class HealthEntry:
    provider: str
    connectivity_status: HealthStatus
    schema_status: HealthStatus
    migration_status: HealthStatus
    config_status: HealthStatus
    overall_health: HealthStatus
    details: dict[str, Any]


@dataclass
class HealthMatrixConfig:
    providers: Sequence[ProviderTarget]


def run_health_matrix(config: Any) -> list[HealthEntry]:
    """
    Execute health checks for each provider and return a stable matrix.

    This is intentionally synchronous for easy invocation from CI tooling.
    """
    targets = _normalize_targets(config)
    return asyncio.run(_run_health_matrix_async(targets))


async def _run_health_matrix_async(targets: Sequence[ProviderTarget]) -> list[HealthEntry]:
    results: list[HealthEntry] = []
    for target in targets:
        results.append(await _evaluate_provider(target))
    return results


def _normalize_targets(config: Any) -> list[ProviderTarget]:
    if isinstance(config, HealthMatrixConfig):
        return list(config.providers)

    if isinstance(config, Sequence) and config and all(isinstance(p, ProviderTarget) for p in config):
        return list(config)  # type: ignore[list-item]

    providers_attr = getattr(config, "providers", None)
    if isinstance(providers_attr, Sequence) and providers_attr and all(isinstance(p, ProviderTarget) for p in providers_attr):
        return list(providers_attr)

    if isinstance(config, Settings):
        provider = (config.db_provider or "").lower()
        url = config.sqlalchemy_database_uri
        return [
            ProviderTarget(
                provider="sqlite",
                enabled=provider == "sqlite",
                url=url if provider == "sqlite" else None,
            ),
            ProviderTarget(
                provider="mysql",
                enabled=provider == "mysql",
                url=url if provider == "mysql" else None,
            ),
        ]

    raise ValueError("Unsupported health matrix config; provide Settings or HealthMatrixConfig.")


async def _evaluate_provider(target: ProviderTarget) -> HealthEntry:
    if not target.enabled:
        return _n_a_entry(target, reason="provider not enabled")

    if not target.url:
        return _fail_entry(target, "Missing connection URL for enabled provider")

    engine = target.engine or _build_engine(target)
    owns_engine = target.engine is None

    try:
        connectivity_status, connectivity_detail = await _check_connectivity(engine)
        if connectivity_status == "FAIL":
            schema_status, migration_status, config_status = ("N/A", "N/A", "N/A")
            schema_detail = {"reason": "skipped due to connectivity failure"}
            migration_detail = {"reason": "skipped due to connectivity failure"}
            config_detail = {"reason": "skipped due to connectivity failure"}
        else:
            schema_status, schema_detail = await _check_schema(engine, target.expected_metadata)
            migration_status, migration_detail = await _check_migration(
                engine, target.expected_migration_version
            )
            config_status, config_detail = await _check_config(
                engine, target.provider, target.expected_config
            )

        overall = _aggregate_overall(
            (connectivity_status, schema_status, migration_status, config_status)
        )
        return HealthEntry(
            provider=target.provider,
            connectivity_status=connectivity_status,
            schema_status=schema_status,
            migration_status=migration_status,
            config_status=config_status,
            overall_health=overall,
            details={
                "connectivity": connectivity_detail,
                "schema": schema_detail,
                "migration": migration_detail,
                "config": config_detail,
            },
        )
    finally:
        if owns_engine:
            await engine.dispose()


def _aggregate_overall(statuses: Iterable[HealthStatus]) -> HealthStatus:
    statuses_list = list(statuses)
    if any(status == "FAIL" for status in statuses_list):
        return "FAIL"
    if all(status == "N/A" for status in statuses_list):
        return "N/A"
    if any(status == "WARN" for status in statuses_list):
        return "WARN"
    return "OK"


def _build_engine(target: ProviderTarget) -> AsyncEngine:
    engine_kwargs: dict[str, Any] = {"echo": False}
    if target.is_sqlite:
        engine_kwargs.update(poolclass=NullPool, connect_args={"check_same_thread": False})
    return create_async_engine(target.url, **engine_kwargs)  # type: ignore[arg-type]


async def _check_connectivity(engine: AsyncEngine) -> tuple[HealthStatus, dict[str, Any]]:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return "OK", {"message": "Connected successfully"}
    except Exception as exc:  # noqa: BLE001
        return "FAIL", {"error": type(exc).__name__, "message": str(exc)}


async def _check_schema(
    engine: AsyncEngine, metadata: Any | None
) -> tuple[HealthStatus, dict[str, Any]]:
    if metadata is None:
        return "N/A", {"reason": "No expected metadata provided"}

    try:
        async with engine.begin() as conn:
            missing, unexpected = await conn.run_sync(
                lambda sync_conn: _compare_tables(sync_conn, metadata)
            )
    except SQLAlchemyError as exc:
        return "FAIL", {"error": type(exc).__name__, "message": str(exc)}

    detail = {
        "missing_tables": sorted(missing),
        "unexpected_tables": sorted(unexpected),
    }
    status: HealthStatus = "OK" if not missing and not unexpected else "FAIL"
    return status, detail


def _compare_tables(sync_conn, metadata) -> tuple[set[str], set[str]]:
    inspector = inspect(sync_conn)
    live_tables = set(inspector.get_table_names())
    expected_tables = set(metadata.tables.keys())
    missing = expected_tables - live_tables
    unexpected = live_tables - expected_tables
    return missing, unexpected


async def _check_migration(
    engine: AsyncEngine, expected_version: str | None
) -> tuple[HealthStatus, dict[str, Any]]:
    try:
        async with engine.begin() as conn:
            versions = await conn.run_sync(_fetch_alembic_versions)
    except SQLAlchemyError as exc:
        return "FAIL", {"error": type(exc).__name__, "message": str(exc)}

    if versions is None:
        if expected_version:
            return "FAIL", {"reason": "alembic_version table missing", "expected": expected_version}
        return "WARN", {"reason": "migration tracking table missing"}

    if not versions:
        if expected_version:
            return "FAIL", {"reason": "no migration versions recorded", "expected": expected_version}
        return "WARN", {"reason": "no migration versions recorded"}

    observed = versions[0]
    if expected_version is None:
        return "WARN", {"reason": "expected migration version not provided", "observed": observed}

    status: HealthStatus = "OK" if observed == expected_version else "FAIL"
    return status, {"expected": expected_version, "observed": observed}


def _fetch_alembic_versions(sync_conn) -> list[str] | None:
    inspector = inspect(sync_conn)
    if not inspector.has_table("alembic_version"):
        return None
    rows = sync_conn.execute(text("SELECT version_num FROM alembic_version")).fetchall()
    return [row[0] for row in rows]


async def _check_config(
    engine: AsyncEngine, provider: str, expected_config: dict[str, Any] | None
) -> tuple[HealthStatus, dict[str, Any]]:
    if not expected_config:
        return "WARN", {"reason": "expected config not provided"}

    try:
        async with engine.begin() as conn:
            actual = await conn.run_sync(lambda sync_conn: _read_config(sync_conn, provider))
    except SQLAlchemyError as exc:
        return "FAIL", {"error": type(exc).__name__, "message": str(exc)}

    mismatched = {}
    for key, expected in expected_config.items():
        actual_value = actual.get(key)
        if actual_value is None:
            mismatched[key] = {"expected": expected, "actual": None}
        elif str(actual_value).lower() != str(expected).lower():
            mismatched[key] = {"expected": expected, "actual": actual_value}

    if mismatched:
        return "FAIL", {"mismatched": mismatched, "observed": actual}
    return "OK", {"observed": actual}


def _read_config(sync_conn, provider: str) -> dict[str, Any]:
    if provider == "mysql":
        row = sync_conn.execute(
            text("SELECT @@character_set_database AS charset, @@collation_database AS collation")
        ).first()
        return dict(row._mapping) if row else {}

    if provider == "sqlite":
        charset_row = sync_conn.execute(text("PRAGMA encoding")).first()
        journal_row = sync_conn.execute(text("PRAGMA journal_mode")).first()
        return {
            "encoding": charset_row[0] if charset_row else None,
            "journal_mode": journal_row[0] if journal_row else None,
        }

    return {}


def _n_a_entry(target: ProviderTarget, reason: str) -> HealthEntry:
    return HealthEntry(
        provider=target.provider,
        connectivity_status="N/A",
        schema_status="N/A",
        migration_status="N/A",
        config_status="N/A",
        overall_health="N/A",
        details={"reason": reason},
    )


def _fail_entry(target: ProviderTarget, message: str) -> HealthEntry:
    return HealthEntry(
        provider=target.provider,
        connectivity_status="FAIL",
        schema_status="N/A",
        migration_status="N/A",
        config_status="N/A",
        overall_health="FAIL",
        details={"connectivity": {"message": message}},
    )
