from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from uuid import uuid4

from app.schemas.openclaw_assistant import (
    EvolutionFeedbackEvent,
    HookChainCreateRequest,
    HookChainRecord,
    HookStatsResponse,
)


class HookChainLedgerServiceV2:
    def __init__(self, ledger_path: Path | None = None) -> None:
        repo_root = Path(__file__).resolve().parents[3]
        self.ledger_path = ledger_path or repo_root / "storage" / "hook_chain_ledger_v2.json"

    def list_hooks(self, status: str | None = None) -> List[HookChainRecord]:
        state = self._load_state()
        hooks = [HookChainRecord.model_validate(it) for it in state.get("hooks", [])]
        if status:
            hooks = [h for h in hooks if h.status == status]
        return hooks

    def create_hook(self, req: HookChainCreateRequest, chapter_id: str) -> HookChainRecord:
        state = self._load_state()
        now = datetime.utcnow()
        hook = HookChainRecord(
            hook_id=f"hook-{uuid4().hex[:10]}",
            introduced_chapter=chapter_id,
            intensity_score=req.intensity_score,
            expected_resolve_chapter=req.expected_resolve_chapter,
            status="open",
            payoff_type=req.payoff_type,
            reader_retention_target=req.reader_retention_target,
            linked_scene_ids=req.linked_scene_ids,
            created_at=now,
            updated_at=now,
        )
        state.setdefault("hooks", []).append(hook.model_dump(mode="json"))
        self._save_state(state)
        return hook

    def resolve_hook(self, hook_id: str, resolve_chapter: str, payoff_type: str | None = None) -> HookChainRecord | None:
        state = self._load_state()
        hooks = state.get("hooks", [])
        now = datetime.utcnow().isoformat() + "Z"
        for i, raw in enumerate(hooks):
            if str(raw.get("hook_id")) != hook_id:
                continue
            raw["status"] = "resolved"
            raw["resolve_chapter"] = resolve_chapter
            if payoff_type:
                raw["payoff_type"] = payoff_type
            raw["updated_at"] = now
            hooks[i] = raw
            self._save_state(state)
            return HookChainRecord.model_validate(raw)
        return None

    def add_feedback_event(self, event: EvolutionFeedbackEvent) -> int:
        state = self._load_state()
        events = state.setdefault("feedback_events", [])
        events.append(event.model_dump(mode="json"))
        self._save_state(state)
        return len(events)

    def stats(self) -> HookStatsResponse:
        hooks = self.list_hooks()
        total = len(hooks)
        open_count = len([h for h in hooks if h.status == "open"])
        resolved_count = len([h for h in hooks if h.status == "resolved"])
        overdue_count = len([h for h in hooks if h.status == "overdue"])
        closure_rate = (resolved_count / total) if total else 0.0
        return HookStatsResponse(
            total=total,
            open=open_count,
            resolved=resolved_count,
            overdue=overdue_count,
            closure_rate=closure_rate,
        )

    def _load_state(self) -> Dict[str, list]:
        if not self.ledger_path.exists():
            return {"hooks": [], "feedback_events": []}
        try:
            obj = json.loads(self.ledger_path.read_text(encoding="utf-8"))
            if not isinstance(obj, dict):
                return {"hooks": [], "feedback_events": []}
            obj.setdefault("hooks", [])
            obj.setdefault("feedback_events", [])
            return obj
        except Exception:
            return {"hooks": [], "feedback_events": []}

    def _save_state(self, state: Dict[str, list]) -> None:
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self.ledger_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
