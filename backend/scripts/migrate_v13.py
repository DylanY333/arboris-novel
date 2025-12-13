#!/usr/bin/env python3
"""Arboris v1.3 schema migration: creative graph + resource_plan.creative_refs_json."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
import sys

from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import create_async_engine

CURRENT_DIR = Path(__file__).resolve().parent
BACKEND_ROOT = CURRENT_DIR.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import settings  # noqa: E402
from app.models import CreativeEdge, CreativeNode, IdeaEvaluationRecord, ResourcePlan  # noqa: E402

TABLES = [CreativeNode.__table__, CreativeEdge.__table__, IdeaEvaluationRecord.__table__]


async def apply_migration(echo: bool = False) -> None:
    engine = create_async_engine(settings.sqlalchemy_database_uri, echo=echo)
    async with engine.begin() as conn:
        def _inspect_columns(sync_conn):
            inspector = inspect(sync_conn)
            try:
                return {col["name"] for col in inspector.get_columns("resource_plans")}
            except Exception:
                return set()

        columns = await conn.run_sync(_inspect_columns)
        if "creative_refs_json" not in columns:
            if conn.engine.dialect.name == "sqlite":
                await conn.execute(text("ALTER TABLE resource_plans ADD COLUMN creative_refs_json JSON"))
            else:
                await conn.execute(text("ALTER TABLE resource_plans ADD COLUMN creative_refs_json JSON NULL"))

        for table in TABLES:
            await conn.run_sync(lambda sync_conn, t=table: t.create(sync_conn, checkfirst=True))
    await engine.dispose()
    print("v1.3 migration completed.")


async def rollback_migration(echo: bool = False) -> None:
    engine = create_async_engine(settings.sqlalchemy_database_uri, echo=echo)
    async with engine.begin() as conn:
        for table in reversed(TABLES):
            await conn.run_sync(lambda sync_conn, t=table: t.drop(sync_conn, checkfirst=True))
        # 刪除 creative_refs_json 欄位：SQLite 不支持，僅對 MySQL 執行
        if conn.engine.dialect.name != "sqlite":
            await conn.execute(text("ALTER TABLE resource_plans DROP COLUMN IF EXISTS creative_refs_json"))
        else:
            print("SQLite 不支持刪除欄位，請手動處理 resource_plans.creative_refs_json")
    await engine.dispose()
    print("v1.3 rollback completed.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Arboris v1.3 schema upgrade")
    parser.add_argument("--rollback", action="store_true", help="Drop the tables/column instead of creating them")
    parser.add_argument("--echo", action="store_true", help="Echo SQL statements")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    action = rollback_migration if args.rollback else apply_migration
    asyncio.run(action(echo=args.echo))


if __name__ == "__main__":
    main()
