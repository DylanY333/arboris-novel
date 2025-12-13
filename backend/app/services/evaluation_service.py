from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from fastapi import HTTPException

from .llm_service import LLMService
from .prompt_service import PromptService
from ..utils.json_utils import remove_think_tags


@dataclass
class EvaluationPayload:
    """章節質檢輸入，後續可擴充 drift_score / rule 檢查等欄位。"""

    project_id: str
    chapter_text: str
    chapter_id: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EvaluationResult:
    """質檢結果占位結構。"""

    passed: bool
    findings: Dict[str, Any] = field(default_factory=dict)
    score: Optional[float] = None
    error: Optional[str] = None
    usage_meta: Optional[Dict[str, Any]] = None


class EvaluationService:
    """
    章節質檢服務占位。
    後續會加入 drift_score / anchor_hit_rate / rule_violation_count 等計算。
    """

    def __init__(
        self,
        session=None,
        llm_service: Optional[LLMService] = None,
        prompt_service: Optional[PromptService] = None,
    ) -> None:
        self.session = session
        self.llm_service = llm_service
        self.prompt_service = prompt_service or (PromptService(session) if session else None)
        self.logger = logging.getLogger(__name__)

    def compute_basic_metrics(
        self,
        *,
        chapter_text: str,
        anchors: Optional[List[str]] = None,
        rules: Optional[List[str]] = None,
        evidence_chunks: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        在沒有模型參與時提供輕量級的可解釋指標，避免質檢完全空白。
        - anchor_hit_rate: 章節中包含錨點的比例
        - rule_violation_count: 章節文本中出現違規關鍵詞次數
        - evidence_coverage: 章節文本覆蓋 evidence 的比例
        - drift_score: 基於錨點缺失與違規的簡單漂移分數（0~1，越小越穩定）
        """
        text_lower = chapter_text.lower()

        # anchor 命中率
        anchors = anchors or []
        anchor_hits = sum(1 for a in anchors if a.lower() in text_lower) if anchors else 0
        anchor_total = len(anchors)
        anchor_hit_rate = anchor_hits / anchor_total if anchor_total else None

        # 規則違反次數
        rules = rules or []
        rule_violation_count = sum(text_lower.count(r.lower()) for r in rules) if rules else 0

        # 證據覆蓋率
        evidence_chunks = evidence_chunks or []
        evidence_hits = sum(1 for e in evidence_chunks if e and e.lower() in text_lower) if evidence_chunks else 0
        evidence_total = len(evidence_chunks)
        evidence_coverage = evidence_hits / evidence_total if evidence_total else None

        # 簡易漂移分數：考慮錨點缺失與違規次數，數值越小代表越穩定
        drift_score = None
        if anchor_hit_rate is not None:
            drift_score = max(0.0, 1.0 - anchor_hit_rate - (rule_violation_count * 0.05))
            drift_score = round(min(drift_score, 1.0), 4)

        return {
            "anchor_hit_rate": anchor_hit_rate,
            "rule_violation_count": rule_violation_count,
            "evidence_coverage": evidence_coverage,
            "drift_score": drift_score,
        }

    async def evaluate_chapter(self, payload: EvaluationPayload) -> EvaluationResult:
        """
        基於 evaluation 提示詞呼叫 LLM，回傳結構化質檢結果。
        若環境未配置 LLM，回傳占位結果但不阻塞流程。
        """
        metadata = payload.metadata or {}
        stage = metadata.get("stage") or "orchestrator.evaluation"
        flow = metadata.get("flow") or "evaluation"
        meter_metadata = {"stage": stage, "flow": flow}
        if metadata.get("mode"):
            meter_metadata["mode"] = metadata.get("mode")
        anchors = metadata.get("anchors") or []
        rules = metadata.get("rules") or []
        evidence_chunks = metadata.get("evidence_chunks") or []
        basic_metrics = self.compute_basic_metrics(
            chapter_text=payload.chapter_text,
            anchors=anchors,
            rules=rules,
            evidence_chunks=evidence_chunks,
        )

        if not self.llm_service or not self.prompt_service:
            return EvaluationResult(
                passed=basic_metrics.get("rule_violation_count", 0) == 0,
                findings=basic_metrics,
                score=basic_metrics.get("drift_score"),
                error="Evaluation 尚未配置 LLM，返回基礎指標",
                usage_meta=None,
            )

        evaluator_prompt = await self.prompt_service.get_prompt("evaluation")
        if not evaluator_prompt:
            return EvaluationResult(
                passed=basic_metrics.get("rule_violation_count", 0) == 0,
                findings=basic_metrics,
                score=basic_metrics.get("drift_score"),
                error="缺少 'evaluation' 提示詞，返回基礎指標",
                usage_meta=None,
            )

        usage_meta: Optional[Dict[str, Any]] = None
        try:
            payload_json = json.dumps(
                {
                    "project_id": payload.project_id,
                    "chapter_id": payload.chapter_id,
                    "chapter_text": payload.chapter_text,
                    "metadata": payload.metadata,
                },
                ensure_ascii=False,
            )
            raw, usage_meta = await self.llm_service.get_llm_response(
                system_prompt=evaluator_prompt,
                conversation_history=[{"role": "user", "content": payload_json}],
                temperature=0.35,
                user_id=payload.metadata.get("user_id") if payload.metadata else None,
                timeout=360.0,
                project_id=payload.project_id,
                chapter_id=payload.chapter_id,
                meter_metadata=meter_metadata,
                flow=flow,
                return_usage=True,
            )
            cleaned = remove_think_tags(raw)
            try:
                data = json.loads(cleaned)
                passed = bool(data.get("passed", True))
                score = data.get("score")
                findings = data.get("findings") or data
                # 將基礎指標併入 findings，確保可觀測
                merged_findings = {**basic_metrics, **(findings if isinstance(findings, dict) else {})}
                if score in (None, ""):
                    score = merged_findings.get("drift_score")
                return EvaluationResult(passed=passed, findings=merged_findings, score=score, error=None, usage_meta=usage_meta)
            except json.JSONDecodeError:
                return EvaluationResult(
                    passed=False,
                    findings=basic_metrics,
                    score=basic_metrics.get("drift_score"),
                    error=cleaned[:500],
                    usage_meta=usage_meta,
                )
        except HTTPException as exc:
            self.logger.warning("Evaluation 失敗: %s", exc.detail)
            return EvaluationResult(
                passed=False,
                findings=basic_metrics,
                score=basic_metrics.get("drift_score"),
                error=str(exc.detail),
                usage_meta=usage_meta,
            )
        except Exception as exc:  # pragma: no cover - 保底防禦
            self.logger.exception("Evaluation 發生未預期錯誤")
            return EvaluationResult(
                passed=False,
                findings=basic_metrics,
                score=basic_metrics.get("drift_score"),
                error=str(exc),
                usage_meta=usage_meta,
            )


__all__ = ["EvaluationPayload", "EvaluationResult", "EvaluationService"]
