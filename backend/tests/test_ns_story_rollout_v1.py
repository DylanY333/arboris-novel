import json
from pathlib import Path

from scripts.tools.combined_corrective_rollout_v1_common import ROLLOUT_OUTPUTS


def test_story_rollout_outputs_and_story_artifact_contract() -> None:
    story = json.loads(Path(ROLLOUT_OUTPUTS["story_artifact"]).read_text())
    summary = json.loads(Path(ROLLOUT_OUTPUTS["summary_json"]).read_text())
    story_text = Path(ROLLOUT_OUTPUTS["story_md"]).read_text()

    assert story["schema"] == "mission_story_artifact_v5_corrective_rollout_v1"
    assert story["chapter_count"] == 15
    assert len(story["chapter_ids"]) == 15
    assert len(story["chapter_functions"]) == 15
    assert summary["chapters_reused_from_pilot"] == ["ch-01", "ch-02", "ch-03"]
    assert summary["chapters_rewritten"] == [f"ch-{idx:02d}" for idx in range(4, 16)]
    assert summary["meta_leak_count"] == 0
    assert summary["v5_no_overwrite_check"]["passed"] is True
    assert summary["pilot_no_overwrite_check"]["passed"] is True
    assert "# 第15章" in story_text
