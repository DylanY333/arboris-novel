from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional


def resolve_tmp_dir(
    factory_root: Optional[Path] = None, prefer_mktemp: bool = True
) -> Path:
    base_dir: Optional[Path] = None
    if factory_root is not None:
        base_dir = Path(factory_root) / "artifacts" / "tmp"

    if prefer_mktemp:
        if base_dir is not None:
            base_dir.mkdir(parents=True, exist_ok=True)
            return Path(
                tempfile.mkdtemp(prefix="factory_tmp_", dir=str(base_dir))
            )
        return Path(tempfile.mkdtemp(prefix="factory_tmp_"))

    if base_dir is not None:
        return base_dir
    return Path(tempfile.gettempdir())
