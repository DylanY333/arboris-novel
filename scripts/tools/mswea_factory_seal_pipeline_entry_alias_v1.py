#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable, Optional

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from scripts.tools import mswea_factory_seal_gate_orchestrator_v1 as delegate

DELEGATE_TOOL = "scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py"


def main(argv: Optional[Iterable[str]] = None) -> int:
    return delegate.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
