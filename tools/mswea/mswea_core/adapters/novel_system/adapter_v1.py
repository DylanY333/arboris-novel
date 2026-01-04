from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional


class NovelSystemAdapter:
    adapter_id = "novel_system"

    def __init__(self, repo_root: Optional[Path] = None) -> None:
        self.repo_root = Path(repo_root) if repo_root else Path.cwd()

    def scope_guard_command(self, job) -> List[str]:
        return self._guard_command(job)

    def evidence_pack_command(self, job) -> List[str]:
        return self._guard_command(job)

    def verify_command(self, job) -> List[str]:
        return self._guard_command(job)

    def missing_guard_blockers(self) -> List[str]:
        return ["missing_guard"]

    def map_exit_code(self, exit_code: int) -> str:
        return "PASS" if exit_code == 0 else "FAIL"

    def _guard_command(self, job) -> List[str]:
        guard_path = self._extract_guard_path(job.taskcard_path)
        if not guard_path:
            return []

        guard_full = self.repo_root / guard_path
        if not guard_full.exists():
            return []

        return ["bash", str(guard_full)]

    def _extract_guard_path(self, taskcard_path: str) -> Optional[Path]:
        taskcard = Path(taskcard_path)
        if not taskcard.exists():
            return None

        text = taskcard.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"guard_cmd\s*[:=]\s*(\S+)", text)
        if not match:
            return None

        raw = match.group(1).strip()
        if "scripts/guards/" in raw:
            rel = raw.split("scripts/guards/")[-1]
            return Path("scripts/guards") / rel

        if raw.endswith(".sh"):
            return Path("scripts/guards") / raw

        return None
