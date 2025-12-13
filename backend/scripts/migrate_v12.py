#!/usr/bin/env python3
"""Arboris v1.2 Phase 1 migration helper."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
import sys

from sqlalchemy.ext.asyncio import create_async_engine

CURRENT_DIR = Path(__file__).resolve().parent
BACKEND_ROOT = CURRENT_DIR.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import settings  # noqa: E402
from app.models import CouncilLog, PersonaState, ResourcePlan, TokenUsage  # noqa: E402

TABLES = [
    ResourcePlan.__table__,
    TokenUsage.__table__,
    CouncilLog.__table__,
    PersonaState.__table__,
]


async def apply_migration(echo: bool = False) -> None:
    engine = create_async_engine(settings.sqlalchemy_database_uri, echo=echo)
    async with engine.begin() as conn:
        for table in TABLES:
            await conn.run_sync(lambda sync_conn, t=table: t.create(sync_conn, checkfirst=True))
    await engine.dispose()


async def rollback_migration(echo: bool = False) -> None:
    engine = create_async_engine(settings.sqlalchemy_database_uri, echo=echo)
    async with engine.begin() as conn:
        for table in reversed(TABLES):
            await conn.run_sync(lambda sync_conn, t=table: t.drop(sync_conn, checkfirst=True))
    await engine.dispose()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Arboris v1.2 schema upgrade")
    parser.add_argument("--rollback", action="store_true", help="Drop the tables instead of creating them")
    parser.add_argument("--echo", action="store_true", help="Echo SQL statements")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    action = rollback_migration if args.rollback else apply_migration
    asyncio.run(action(echo=args.echo))
    if args.rollback:
        print("Rollback completed. Tables removed.")
    else:
        print("Migration completed. Tables are ready.")


if __name__ == "__main__":
    main()
