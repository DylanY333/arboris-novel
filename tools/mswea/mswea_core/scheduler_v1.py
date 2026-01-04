from __future__ import annotations

from typing import Dict, Iterable, List, Sequence


def _deps_satisfied(job_id: str, dependencies: Dict[str, List[str]], states: Dict[str, str]) -> bool:
    deps = dependencies.get(job_id, [])
    return all(states.get(dep) == "PASS" for dep in deps)


def _mutex_conflict(job_id: str, mutex_groups: Sequence[Sequence[str]], running: Iterable[str]) -> bool:
    running_set = set(running)
    for group in mutex_groups:
        if job_id in group and running_set.intersection(group):
            return True
    return False


def compute_runnable(jobs: List[dict], coordination: dict, running_jobs: List[str], worker_slots: int = 2) -> List[str]:
    states = {j["job_id"]: j["state"] for j in jobs}
    dependencies = coordination.get("dependencies", {})
    mutex_groups = coordination.get("mutex_groups", [])
    priority = coordination.get("priority", {})

    candidates = [
        j["job_id"]
        for j in jobs
        if j["state"] == "QUEUED"
        and _deps_satisfied(j["job_id"], dependencies, states)
        and not _mutex_conflict(j["job_id"], mutex_groups, running_jobs)
    ]

    candidates.sort(key=lambda jid: (-int(priority.get(jid, 0)), jid))

    available = max(worker_slots - len(running_jobs), 0)
    return candidates[:available]
