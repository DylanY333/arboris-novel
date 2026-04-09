from __future__ import annotations

import asyncio
from dataclasses import asdict
from typing import Any

from ..core.config import settings
from ..qa.db_health_matrix import HealthMatrixConfig, ProviderTarget, run_health_matrix
from ..schemas.dbqa import DBQAHealthEntryRead, DBQAHealthMatrixRead


class DBQARuntimeService:
    def __init__(self, config: Any | None = None) -> None:
        self.settings = config or settings

    def build_config(self) -> HealthMatrixConfig:
        provider = (getattr(self.settings, "db_provider", "") or "").lower()
        url = getattr(self.settings, "sqlalchemy_database_uri", None)
        return HealthMatrixConfig(
            providers=[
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
        )

    async def get_health_matrix(self) -> DBQAHealthMatrixRead:
        matrix = await asyncio.to_thread(run_health_matrix, self.build_config())
        active_provider = (getattr(self.settings, "db_provider", "") or "").lower()
        enabled_providers = [entry.provider for entry in matrix if entry.overall_health != "N/A"]
        return DBQAHealthMatrixRead(
            active_provider=active_provider,
            enabled_providers=enabled_providers,
            providers=[DBQAHealthEntryRead.model_validate(asdict(entry)) for entry in matrix],
        )

    async def get_provider_health(self, provider: str) -> DBQAHealthEntryRead:
        normalized = provider.lower()
        matrix = await self.get_health_matrix()
        for entry in matrix.providers:
            if entry.provider.lower() == normalized:
                return entry
        raise KeyError(provider)
