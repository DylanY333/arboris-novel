import json
from pathlib import Path

from scripts.tools.combined_corrective_rollout_v1_common import ROLLOUT_NARRATIVE_OUTPUTS


def test_narrativeux_rollout_packet_has_full_book_cross_surface_ids() -> None:
    packet = json.loads(Path(ROLLOUT_NARRATIVE_OUTPUTS["json"]).read_text())
    assert packet["schema"] == "ui_human_packet_v5_corrective_rollout_v1"
    assert packet["status"] == "PASS"
    assert packet["engine_id"] == "ENG-EXPLOSIVE-INVESTIGATION"
    assert packet["selected_branch_id"] == "branch-2"
    assert len(packet["chapter_obligation_ids"]) == 15
    assert len(packet["scene_obligation_ids"]) >= 15
    assert packet["release_status"] == "HOLD"
    assert packet["release_reason_codes"] == ["RH-STAB-001"]
    for surface, snapshot in packet["cross_surface_snapshot"].items():
        assert snapshot["engine_id"] == packet["engine_id"], surface
        assert snapshot["engine_version"] == packet["engine_version"], surface
        assert snapshot["selected_branch_id"] == packet["selected_branch_id"], surface
        assert snapshot["voice_registry_version"] == packet["voice_registry_version"], surface
