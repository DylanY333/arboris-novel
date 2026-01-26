#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"

echo "=== INFRA-P6-2B-BATCH-EXECUTE-V1 | RUN_ALL ==="

required_env=(
  "PLANE_TASKS_PATH"
  "PLANE_SSH_HOST"
  "PLANE_SSH_USER"
  "PLANE_SSH_PORT"
  "PLANE_URL"
  "PLANE_STATUS_INITIAL"
  "PLANE_STATUS_FINAL"
  "PLANE_STATUS_BLOCKED"
  "PLANE_API_KEY_PATH"
  "PLANE_REPO_ROOT"
  "FACTORY_ROOT"
)

for var in "${required_env[@]}"; do
  if [[ -z "${!var:-}" ]]; then
    echo "RESULT=FAIL reason=missing_env:${var}"
    exit 1
  fi
done

if [[ ! -f "${PLANE_TASKS_PATH}" ]]; then
  echo "RESULT=FAIL reason=missing_tasks_path:${PLANE_TASKS_PATH}"
  exit 1
fi

workspace_status="$(git status --porcelain)"
if [[ -n "${workspace_status}" ]]; then
  echo "RESULT=FAIL reason=dirty_workspace"
  printf "%s\n" "${workspace_status}"
  exit 1
fi

branch_name="$(git rev-parse --abbrev-ref HEAD)"
if [[ "${branch_name}" == "main" || "${branch_name}" == "master" ]]; then
  echo "RESULT=FAIL reason=branch_not_new:${branch_name}"
  exit 1
fi

if git rev-parse --abbrev-ref --symbolic-full-name @{u} >/dev/null 2>&1; then
  echo "RESULT=FAIL reason=branch_has_upstream:${branch_name}"
  exit 1
fi

registry_output="$(python3 scripts/tools/mswea_factory_task_registry_sync_v1.py \
  --factory-root "${FACTORY_ROOT}" \
  --repo-root "${ROOT}")"
printf "%s\n" "${registry_output}"
if ! printf "%s\n" "${registry_output}" | grep -q "^RESULT=PASS$"; then
  echo "RESULT=FAIL reason=registry_preflight"
  exit 1
fi

remote_registry_path="${PLANE_REGISTRY_PATH:-${PLANE_REPO_ROOT}/task_registry/overall_task_map_v2.json}"
remote_output_root="${PLANE_OUTPUT_ROOT:-/tmp/p6-2b-batch}"
local_evidence_root="${PLANE_EVIDENCE_ROOT:-/tmp/p6-2b-batch-evidence}"

executed_count=0

while IFS=$'\t' read -r task_id project domain action _rest; do
  task_id="${task_id%$'\r'}"
  project="${project%$'\r'}"
  domain="${domain%$'\r'}"
  action="${action%$'\r'}"

  if [[ -z "${task_id}" ]]; then
    continue
  fi
  if [[ "${task_id}" == "task_id" ]]; then
    continue
  fi
  if [[ "${action}" != "execute" ]]; then
    continue
  fi

  if [[ -z "${project}" || -z "${domain}" ]]; then
    echo "RESULT=FAIL reason=missing_columns:${task_id}"
    exit 1
  fi

  executed_count=$((executed_count + 1))
  echo "TASK_EXEC_START=${task_id}"

  task_stdout="/tmp/${task_id}_stdout.txt"
  task_payload="/tmp/${task_id}_payload.json"
  : > "${task_stdout}"

  remote_output_dir="${remote_output_root}/${task_id}"
  remote_command='python3 -u "'"${PLANE_REPO_ROOT}"'/scripts/tools/plane_writeback_v1.py"'" \
    --payload-stdin \
    --output-dir "'"${remote_output_dir}"'" \
    --repo-root "'"${PLANE_REPO_ROOT}"'" \
    --plane-url "'"${PLANE_URL}"'" \
    --api-key "$(cat '"${PLANE_API_KEY_PATH}"')" \
    --workspace "'"${domain}"'" \
    --project "'"${project}"'" \
    --match-token "'"${task_id}"'" \
    --status-initial "'"${PLANE_STATUS_INITIAL}"'" \
    --status-final "'"${PLANE_STATUS_FINAL}"'" \
    --status-blocked "'"${PLANE_STATUS_BLOCKED}"'" \
    --registry-path "'"${remote_registry_path}"'"'

  emit_cmd=(
    scripts/tools/emit_sealed_payload_v1.sh
    --task-id "${task_id}"
    --guard-result PASS
    --stdout-path "${task_stdout}"
    --payload-path "${task_payload}"
    --remote-host "${PLANE_SSH_HOST}"
    --remote-user "${PLANE_SSH_USER}"
    --ssh-port "${PLANE_SSH_PORT}"
    --remote-command "${remote_command}"
  )
  if [[ -n "${PLANE_SSH_IDENTITY:-}" ]]; then
    emit_cmd+=(--ssh-identity "${PLANE_SSH_IDENTITY}")
  fi

  "${emit_cmd[@]}" | tee "${task_stdout}"

  if ! rg -q "WRITEBACK_OK=true" "${task_stdout}"; then
    echo "RESULT=FAIL reason=writeback_not_ok:${task_id}"
    exit 1
  fi
  if ! rg -q "IDEMPOTENCY_RESULT=PASS" "${task_stdout}"; then
    echo "RESULT=FAIL reason=idempotency_not_pass:${task_id}"
    exit 1
  fi
  if ! rg -q "DRIFT_FOUND=0" "${task_stdout}"; then
    echo "RESULT=FAIL reason=drift_found:${task_id}"
    exit 1
  fi

  local_evidence_dir="${local_evidence_root}/${task_id}"
  mkdir -p "${local_evidence_dir}"

  scp_opts=(-o BatchMode=yes -P "${PLANE_SSH_PORT}")
  if [[ -n "${PLANE_SSH_IDENTITY:-}" ]]; then
    scp_opts+=(-i "${PLANE_SSH_IDENTITY}")
  fi

  scp "${scp_opts[@]}" "${PLANE_SSH_USER}@${PLANE_SSH_HOST}:${remote_output_dir}/status.json" "${local_evidence_dir}/status.json"
  scp "${scp_opts[@]}" "${PLANE_SSH_USER}@${PLANE_SSH_HOST}:${remote_output_dir}/handoff.json" "${local_evidence_dir}/handoff.json"
  scp "${scp_opts[@]}" "${PLANE_SSH_USER}@${PLANE_SSH_HOST}:${remote_output_dir}/idempotency_report.json" "${local_evidence_dir}/idempotency_report.json"
  scp "${scp_opts[@]}" "${PLANE_SSH_USER}@${PLANE_SSH_HOST}:${remote_output_dir}/drift_report.json" "${local_evidence_dir}/drift_report.json"

  idempotency_result="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["result"])' "${local_evidence_dir}/idempotency_report.json")"
  drift_found="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["drift_found"])' "${local_evidence_dir}/drift_report.json")"

  if [[ "${idempotency_result}" != "PASS" ]]; then
    echo "RESULT=FAIL reason=idempotency_report_not_pass:${task_id}"
    exit 1
  fi
  if [[ "${drift_found}" != "0" ]]; then
    echo "RESULT=FAIL reason=drift_report_found:${task_id}"
    exit 1
  fi

  echo "TASK_EXEC_RESULT=PASS"
done < "${PLANE_TASKS_PATH}"

if [[ "${executed_count}" -eq 0 ]]; then
  echo "RESULT=FAIL reason=no_execute_tasks"
  exit 1
fi

echo "=== INFRA-P6-2B-BATCH-EXECUTE-V1 | PASS ==="
