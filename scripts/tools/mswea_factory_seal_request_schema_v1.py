#!/usr/bin/env python3
from __future__ import annotations

import json
from typing import List, Tuple


REQUIRED_FIELDS = (
    "request_id",
    "repo",
    "git_station_root",
    "source_branch",
    "merge_chain",
    "tag",
    "guards",
)

REQUIRED_TAG_FIELDS = ("name", "message")


def validate_request(payload: dict) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    if not isinstance(payload, dict):
        return False, ["request must be an object"]

    for field in REQUIRED_FIELDS:
        if field not in payload:
            errors.append(f"missing_field:{field}")

    if errors:
        return False, errors

    for field in ("request_id", "repo", "git_station_root", "source_branch"):
        if not isinstance(payload.get(field), str) or not payload.get(field):
            errors.append(f"invalid:{field}")

    merge_chain = payload.get("merge_chain")
    if not isinstance(merge_chain, list) or not merge_chain:
        errors.append("invalid:merge_chain")
    else:
        if "main" not in [str(item) for item in merge_chain]:
            errors.append("merge_chain_missing_main")

    tag = payload.get("tag")
    if not isinstance(tag, dict):
        errors.append("invalid:tag")
    else:
        for field in REQUIRED_TAG_FIELDS:
            if not isinstance(tag.get(field), str) or not tag.get(field):
                errors.append(f"invalid:tag.{field}")

    guards = payload.get("guards")
    if not isinstance(guards, list):
        errors.append("invalid:guards")

    return len(errors) == 0, errors


def load_request(path: str) -> dict:
    return json.loads(open(path, "r", encoding="utf-8").read())
