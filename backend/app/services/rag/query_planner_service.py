from __future__ import annotations

from typing import Any, Dict, List

from ...schemas.rag_author import AuthorSceneRequest


class QueryPlannerService:
    """
    Mechanical extraction of the legacy orchestrator query planning.
    Produces the same list-of-dict plan that the orchestrator previously built inline.
    """

    def plan(self, asr: AuthorSceneRequest) -> List[Dict[str, Any]]:
        from .orchestrator_v3_service import _legacy_build_query_plan

        return _legacy_build_query_plan(asr)
