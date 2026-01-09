from tools.mswea.mswea_core.schedule.priority_scorer_v1 import score_task


def test_priority_scorer_deterministic() -> None:
    base = score_task("A", {"priority": 2, "downstream_count": 3, "age_rank": 1})
    assert base == 2 * 100 + 3 * 10 + 1


def test_priority_scorer_missing_fields() -> None:
    score = score_task("A", {})
    assert score == 0


def test_priority_scorer_ordering() -> None:
    a = score_task("A", {"priority": 1, "downstream_count": 0, "age_rank": 5})
    b = score_task("B", {"priority": 1, "downstream_count": 1, "age_rank": 0})
    assert b > a
