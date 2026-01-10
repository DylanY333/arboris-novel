#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="MSWEA-FACTORY-003"
POLICY="PASS"

echo "TASK_ID=${TASK_ID}"

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

factory_root="${tmp_dir}/factory"
repo_root="${tmp_dir}/repo"
git_station_root="${tmp_dir}/git_station"
artifacts_root="${tmp_dir}/artifacts"

mkdir -p "${repo_root}" "${git_station_root}" "${artifacts_root}"

python3 "${ROOT}/scripts/tools/mswea_factory_init_v1.py" --root "${factory_root}"
python3 "${ROOT}/scripts/tools/mswea_factory_register_project_v1.py" \
  --factory-root "${factory_root}" \
  --project-id "novel-system" \
  --repo-root "${repo_root}" \
  --git-station-root "${git_station_root}" \
  --artifacts-root "${artifacts_root}" \
  --remote "bshare" \
  --default-branch "main"

FACTORY_ROOT="${factory_root}" python3 - <<'PY'
import json
import os
from pathlib import Path

factory_root = Path(os.environ["FACTORY_ROOT"])
registry = factory_root / "registry.json"
data = json.loads(registry.read_text(encoding="utf-8"))
projects = data.get("projects", [])
if not projects or projects[0].get("project_id") != "novel-system":
    raise SystemExit(1)
PY

if ! python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_register_project_v1.py; then
  POLICY="FAIL"
fi

echo "POLICY_MSWEA_FACTORY_003=${POLICY}"
if [ "${POLICY}" != "PASS" ]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
