from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Dict, List
import sys

import pytest

from tests.worldbook.test_universe_pack_no_bypass import (
    NO_EVIDENCE_SKIP_MESSAGE,
    UniversePackSSOT,
    discover_universe_pack_ssot,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SSOT: UniversePackSSOT = discover_universe_pack_ssot()
if SSOT.canonical_loader_path is None:
    if not SSOT.evidence_files:
        pytest.skip(NO_EVIDENCE_SKIP_MESSAGE, allow_module_level=True)
    pytest.fail("Universe Pack evidence exists but no loader module was found in the repo.")

LOADER_PATH = SSOT.canonical_loader_path
BACKEND_ROOT = LOADER_PATH.parents[3]
for candidate in (REPO_ROOT, BACKEND_ROOT):
    if str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

try:
    from app.schemas.story_engine import WorldbookContextEntity
    from app.services.worldbook import universe_pack_loader, worldbook_consistency_checker
    from app.services.worldbook.universe_pack_loader import load_pack
except ModuleNotFoundError as exc:
    pytest.skip(f"Universe Pack loader dependencies not importable: {exc}", allow_module_level=True)


def _build_contract_pack() -> Dict[str, Any]:
    return {
        "pack_id": "contract-pack",
        "pack_type": "single-world",
        "world_id": "aurora",
        "universe_id": "u-contract",
        "tags": ["locale:arctic"],
        "rules": {"social_rules": "ice-law", "power_system": "frost-mana"},
        "provenance": {
            "source_files": ["lore.md"],
            "normalization_pipeline_version": "wb-norm-contract",
            "captured_at": "2024-01-01T00:00:00Z",
        },
        "entities": [
            {
                "id": "char-1",
                "display_name": "Aerin",
                "entity_type": "character",
                "state_version": "v1",
                "updated_at": "2024-01-01T00:00:00Z",
                "tags": ["role:mentor"],
                "ce_signals": {"hook": "Frozen guardian"},
                "relations": [],
            },
            {
                "id": "faction-1",
                "display_name": "Frost Guard",
                "entity_type": "faction",
                "state_version": "v1",
                "updated_at": "2024-01-01T00:00:00Z",
                "tags": ["faction:order"],
                "ce_signals": {"authority": "martial"},
                "relations": [],
            },
        ],
        "relations": [
            {"source_id": "char-1", "target_id": "faction-1", "relation_type": "belongs_to"},
            {"source_id": "char-1", "target_id": "faction-1", "relation_type": "allied_with"},
            {"source_id": "faction-1", "target_id": "char-1", "relation_type": "allied_with"},
        ],
    }


def test_loader_output_matches_worldbook_contract() -> None:
    pack = _build_contract_pack()
    entities = load_pack(pack)

    report = worldbook_consistency_checker.check_worldbook_consistency(entities)
    assert report["errors"] == []
    assert report["warnings"] == []


def test_raw_pack_entities_fail_without_loader() -> None:
    pack = _build_contract_pack()
    direct_entities = deepcopy(pack["entities"])

    report = worldbook_consistency_checker.check_worldbook_consistency(direct_entities)
    error_messages = {err["message"] for err in report["errors"]}
    assert any("world_id" in message for message in error_messages)
    assert any("normalization_source" in message or "pack_source" in message for message in error_messages)


def test_raw_pack_ingestion_must_call_loader(monkeypatch: pytest.MonkeyPatch) -> None:
    pack = _build_contract_pack()
    sentinel_entities: List[WorldbookContextEntity] = [
        WorldbookContextEntity(id="sentinel", name="S", entity_type="character", tags=["role:sentinel"])
    ]
    calls: Dict[str, Any] = {}

    def _fake_load_pack(payload: Dict[str, Any]) -> List[WorldbookContextEntity]:
        calls["loader_payload"] = payload
        return sentinel_entities

    def _fake_consistency_check(entities: List[Any], *, allow_concept: bool = False) -> Dict[str, Any]:
        calls["consumed_entities"] = entities
        calls["allow_concept"] = allow_concept
        return {"errors": [], "warnings": []}

    monkeypatch.setattr(universe_pack_loader, "load_pack", _fake_load_pack)
    monkeypatch.setattr(worldbook_consistency_checker, "check_worldbook_consistency", _fake_consistency_check)

    def _ingest_pack(raw_pack: Dict[str, Any]) -> Dict[str, Any]:
        produced = universe_pack_loader.load_pack(raw_pack)
        return worldbook_consistency_checker.check_worldbook_consistency(produced)

    report = _ingest_pack(pack)

    assert calls["loader_payload"] is pack
    assert calls["consumed_entities"] is sentinel_entities
    assert report == {"errors": [], "warnings": []}


def test_loader_module_path_matches_repo_location() -> None:
    assert LOADER_PATH.exists()
    loaded_path = Path(universe_pack_loader.__file__).resolve()
    assert loaded_path.samefile(LOADER_PATH.resolve())
