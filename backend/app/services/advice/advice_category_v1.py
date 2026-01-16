from __future__ import annotations


ALLOWED_ADVICE_CATEGORIES = {
    "structure",
    "style",
    "clarity",
    "plot",
    "character",
    "other",
}


def validate_advice_category_v1(category: str | None) -> str | None:
    if category is None:
        return None
    if category not in ALLOWED_ADVICE_CATEGORIES:
        raise ValueError("invalid category")
    return category


__all__ = ["ALLOWED_ADVICE_CATEGORIES", "validate_advice_category_v1"]
