import json
from pathlib import Path

from scripts.tools.combined_corrective_story_v1_common import NARRATIVE_OUTPUTS


def test_narrativeux_corrective_packet_has_cross_surface_ids() -> None:
    packet = json.loads(Path(NARRATIVE_OUTPUTS["json"]).read_text())
    assert packet["schema"] == "ui_human_packet_v5_corrective_v1"
    assert packet["status"] == "PASS"
    assert packet["engine_id"] == "ENG-EXPLOSIVE-INVESTIGATION"
    assert packet["selected_branch_id"] == "branch-2"
    assert packet["voice_registry_version"]
    assert packet["chapter_obligation_ids"] == ["ch-01", "ch-02", "ch-03"]
    assert packet["scene_obligation_ids"] == ["sc-01-01", "sc-02-01", "sc-03-01"]
    for surface, snapshot in packet["cross_surface_snapshot"].items():
        assert snapshot["engine_id"] == packet["engine_id"], surface
        assert snapshot["engine_version"] == packet["engine_version"], surface
        assert snapshot["selected_branch_id"] == packet["selected_branch_id"], surface
        assert snapshot["voice_registry_version"] == packet["voice_registry_version"], surface
