"""
Enforces NS-WB-016: Universe Pack Loader/Normalizer must be the only entry point
from raw pack payloads into WorldbookEntity v2 downstream consumers.
"""
from __future__ import annotations

from pathlib import Path

import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.universe_pack_bypass_guard import find_bypass_violations


def test_no_raw_pack_access_outside_loader() -> None:
    violations = find_bypass_violations()
    assert not violations, f"Found raw Universe Pack access outside loader/normalizer: {violations}"


def test_guard_flags_direct_pack_reads(tmp_path: Path) -> None:
    suspect = tmp_path / "rogue_reader.py"
    suspect.write_text("open('universe_packs/pack.json').read()", encoding="utf-8")

    violations = find_bypass_violations(extra_files=[suspect])
    assert any("rogue_reader.py" in str(path) for path, _ in violations)
