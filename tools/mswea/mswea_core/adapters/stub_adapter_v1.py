from __future__ import annotations

from typing import List


class StubAdapter:
    adapter_id = "stub"

    def evidence_pack_command(self, job) -> List[str]:
        return ["bash", "-lc", "echo ok"]

    def verify_command(self, job) -> List[str]:
        return ["bash", "-lc", "echo ok"]
