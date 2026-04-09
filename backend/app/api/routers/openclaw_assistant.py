from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from ...core.dependencies import get_current_user
from ...schemas.openclaw_assistant import (
    EvolutionFeedbackEvent,
    EvolutionFeedbackResponse,
    HookChainCreateRequest,
    HookChainRecord,
    HookResolveRequest,
    HookStatsResponse,
    OpenClawAssistantRequest,
    OpenClawAssistantResponse,
)
from ...schemas.user import UserInDB
from ...services.hook_chain_ledger_service_v2 import HookChainLedgerServiceV2
from ...services.openclaw_assistant_service import OpenClawAssistantService

router = APIRouter(prefix="/api/openclaw", tags=["OpenClaw Assistant"])


@router.post("/assistant", response_model=OpenClawAssistantResponse)
async def build_assistant_plan(
    payload: OpenClawAssistantRequest,
    current_user: UserInDB = Depends(get_current_user),
) -> OpenClawAssistantResponse:
    _ = current_user
    return OpenClawAssistantService().build_response(payload)


@router.get("/hooks", response_model=list[HookChainRecord])
async def list_hooks(
    status_filter: str | None = None,
    current_user: UserInDB = Depends(get_current_user),
) -> list[HookChainRecord]:
    _ = current_user
    return HookChainLedgerServiceV2().list_hooks(status=status_filter)


@router.post("/hooks", response_model=HookChainRecord)
async def create_hook(
    payload: HookChainCreateRequest,
    chapter_id: str,
    current_user: UserInDB = Depends(get_current_user),
) -> HookChainRecord:
    _ = current_user
    return HookChainLedgerServiceV2().create_hook(payload, chapter_id=chapter_id)


@router.post("/hooks/{hook_id}/resolve", response_model=HookChainRecord)
async def resolve_hook(
    hook_id: str,
    payload: HookResolveRequest,
    current_user: UserInDB = Depends(get_current_user),
) -> HookChainRecord:
    _ = current_user
    rec = HookChainLedgerServiceV2().resolve_hook(
        hook_id=hook_id,
        resolve_chapter=payload.resolve_chapter,
        payoff_type=payload.payoff_type,
    )
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="hook_not_found")
    return rec


@router.get("/hooks/stats", response_model=HookStatsResponse)
async def hook_stats(
    current_user: UserInDB = Depends(get_current_user),
) -> HookStatsResponse:
    _ = current_user
    return HookChainLedgerServiceV2().stats()


@router.post("/feedback", response_model=EvolutionFeedbackResponse)
async def add_feedback(
    payload: EvolutionFeedbackEvent,
    current_user: UserInDB = Depends(get_current_user),
) -> EvolutionFeedbackResponse:
    _ = current_user
    count = HookChainLedgerServiceV2().add_feedback_event(payload)
    return EvolutionFeedbackResponse(accepted=True, event_count=count, latest=payload)
