from __future__ import annotations

from typing import Any, Dict, List, Literal

from pydantic import BaseModel, Field


class DimensionScore(BaseModel):
    score: float
    rationale: str
    evidence: List[str] = Field(default_factory=list)


class SceneEvaluationResult(BaseModel):
    overall_score: float
    scene_scores: Dict[str, DimensionScore]
    mode: Literal["full", "degraded"]
    warnings: List[str] = Field(default_factory=list)
    inputs_used: Dict[str, Any] = Field(default_factory=dict)
    rubric_refs: List[str] = Field(default_factory=list)
    suggested_edits: List[str] = Field(default_factory=list)

    def to_evaluator_context(self) -> Dict[str, Any]:
        return {
            "overall_score": self.overall_score,
            "scene_scores": {name: score.model_dump() for name, score in self.scene_scores.items()},
            "mode": self.mode,
            "warnings": list(self.warnings),
            "rubric_refs": list(self.rubric_refs),
            "suggested_edits": list(self.suggested_edits),
            "inputs_used": dict(self.inputs_used),
        }


__all__ = ["DimensionScore", "SceneEvaluationResult"]
