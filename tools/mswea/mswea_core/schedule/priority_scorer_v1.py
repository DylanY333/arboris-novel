from __future__ import annotations

from typing import Any, Dict


def score_task(task_id: str, context: Dict[str, Any]) -> int:
    priority = 0
    if isinstance(context.get("priority"), int):
        priority = int(context["priority"])

    downstream = context.get("downstream_count", 0)
    if not isinstance(downstream, int):
        downstream = 0

    age_rank = context.get("age_rank", 0)
    if not isinstance(age_rank, int):
        age_rank = 0

    score = priority * 100 + downstream * 10 + age_rank
    return score
