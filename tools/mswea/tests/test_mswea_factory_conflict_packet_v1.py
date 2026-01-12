import subprocess
from pathlib import Path


def test_conflict_packet_written(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    patch_path = tmp_path / "patch.format.patch"
    patch_path.write_text("patch\n", encoding="utf-8")

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_conflict_packet_v1.py",
            "--factory-root",
            str(factory_root),
            "--request-id",
            "REQ-1",
            "--reason-code",
            "merge_conflict",
            "--patch-path",
            str(patch_path),
            "--conflict-file",
            "file_a.txt",
            "--suggested-action",
            "MANUAL",
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    packet_dir = factory_root / "decision_inbox" / "conflicts" / "REQ-1"
    assert (packet_dir / "conflict_packet.json").exists()
    assert (packet_dir / "patch_content.patch").exists()
