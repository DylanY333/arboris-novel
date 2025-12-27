from __future__ import annotations

from app.api.routers import api_router
from app.api.writingdesk_snapshot_api_v1 import router as writingdesk_snapshot_router

api_router.include_router(writingdesk_snapshot_router)

__all__ = ["api_router"]
