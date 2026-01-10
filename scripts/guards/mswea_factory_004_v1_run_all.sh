#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="MSWEA-FACTORY-004"
POLICY="PASS"

echo "TASK_ID=${TASK_ID}"

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

factory_root="${tmp_dir}/factory"
repo_root="${tmp_dir}/repo"
git_station_root="${tmp_dir}/git_station"
artifacts_root="${tmp_dir}/artifacts"

mkdir -p "${factory_root}" "${git_station_root}/.git" "${artifacts_root}"

mkdir -p "${repo_root}/scripts/guards" "${repo_root}/scripts/tools"
cat > "${repo_root}/scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh" <<'SH'
#!/usr/bin/env bash
exit 0
SH
chmod +x "${repo_root}/scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh"

cat > "${repo_root}/scripts/tools/mswea_local_exec_v1.py" <<'PY'
#!/usr/bin/env python3
print("LOCAL_EXEC_PREFLIGHT=OK")
PY
chmod +x "${repo_root}/scripts/tools/mswea_local_exec_v1.py"

cat > "${factory_root}/registry.json" <<JSON
{
  "factory_root": "${factory_root}",
  "projects": [
    {
      "project_id": "novel-system",
      "repo_root": "${repo_root}",
      "git_station_root": "${git_station_root}",
      "artifacts_root": "${artifacts_root}",
      "remote": "bshare",
      "default_branch": "main",
      "status": "active"
    }
  ]
}
JSON

python3 "${ROOT}/scripts/tools/mswea_factory_healthcheck_v1.py" \
  --factory-root "${factory_root}"

if [ ! -f "${factory_root}/dashboards/factory_status_v1.md" ]; then
  echo "FAIL: missing dashboard"
  POLICY="FAIL"
fi

if ! python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_healthcheck_v1.py; then
  POLICY="FAIL"
fi

echo "POLICY_MSWEA_FACTORY_004=${POLICY}"
if [ "${POLICY}" != "PASS" ]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
