#!/usr/bin/env python3
"""MSWEA-040 canonical key v1 (stdlib-only, deterministic)."""

from __future__ import annotations

import hashlib


def _sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _normalize_task_type(task_type: str) -> str:
    return task_type.strip().lower()


def _normalize_source(source: str) -> str:
    # Normalize to a stable, repo-relative, path-like identifier.
    normalized = source.strip().replace("\\", "/")
    return normalized.lstrip("/")


def _normalize_payload(payload_text: str) -> str:
    # Normalize line endings and trim trailing whitespace for stability.
    text = payload_text.replace("\r\n", "\n").replace("\r", "\n")
    return text.rstrip()


def compute_canonical_key(task_type: str, source: str, payload_text: str) -> str:
    normalized_task_type = _normalize_task_type(task_type)
    normalized_source = _normalize_source(source)
    normalized_payload_hash = _sha256_hex(_normalize_payload(payload_text))
    raw = f"{normalized_task_type}|{normalized_source}|{normalized_payload_hash}"
    return _sha256_hex(raw)
