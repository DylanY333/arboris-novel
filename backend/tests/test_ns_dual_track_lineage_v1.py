import json
from pathlib import Path

from scripts.tools.dual_track_followup_v1_common import STORY_LINEAGE_ID, TRACK_A_FAMILY_ID, TRACK_B_FAMILY_ID


def test_dual_track_lineage_outputs_and_matrix() -> None:
    verification = json.loads(Path("/Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_verification_v1.json").read_text())
    manifest = json.loads(Path("/Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_v1/dual_track_lineage_bindings_v1.json").read_text())
    matrix_md = Path("/Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_matrix_v1.md").read_text()

    families = {row["artifact_family_id"] for row in manifest["bindings"]}
    assert verification["status"] == "PASS"
    assert manifest["story_lineage_id"] == STORY_LINEAGE_ID
    assert TRACK_A_FAMILY_ID in families
    assert TRACK_B_FAMILY_ID in families
    assert "matched_rollout_review_packet" in matrix_md
