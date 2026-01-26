#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: emit_sealed_payload_v1.sh \
  --task-id <task_id> \
  --guard-result <PASS|FAIL> \
  --stdout-path <stdout_path> \
  --payload-path <payload_json_path> \
  --remote-host <host> \
  --remote-command <command> \
  [--commit-sha <sha>] \
  [--diff-summary <summary>] \
  [--remote-user <user>] \
  [--ssh-port <port>] \
  [--ssh-identity <identity_file>]

The remote command must accept the payload on stdin, e.g.
  python3 -u scripts/tools/plane_writeback_v1.py --payload-stdin --output-dir /tmp/p6-1b --plane-url ...
EOF
}

task_id=""
guard_result=""
stdout_path=""
payload_path=""
remote_host=""
remote_command=""
commit_sha=""
diff_summary=""
remote_user=""
ssh_port=""
ssh_identity=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --task-id) task_id="$2"; shift 2 ;;
    --guard-result) guard_result="$2"; shift 2 ;;
    --stdout-path) stdout_path="$2"; shift 2 ;;
    --payload-path) payload_path="$2"; shift 2 ;;
    --remote-host) remote_host="$2"; shift 2 ;;
    --remote-command) remote_command="$2"; shift 2 ;;
    --commit-sha) commit_sha="$2"; shift 2 ;;
    --diff-summary) diff_summary="$2"; shift 2 ;;
    --remote-user) remote_user="$2"; shift 2 ;;
    --ssh-port) ssh_port="$2"; shift 2 ;;
    --ssh-identity) ssh_identity="$2"; shift 2 ;;
    --help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage; exit 2 ;;
  esac
done

if [[ -z "$task_id" || -z "$guard_result" || -z "$stdout_path" || -z "$payload_path" || -z "$remote_host" || -z "$remote_command" ]]; then
  echo "Missing required arguments." >&2
  usage
  exit 2
fi

python3 scripts/tools/sealed_result_payload_v1.py \
  --task-id "$task_id" \
  --guard-result "$guard_result" \
  --stdout-path "$stdout_path" \
  --payload-path "$payload_path" \
  ${commit_sha:+--commit-sha "$commit_sha"} \
  ${diff_summary:+--diff-summary "$diff_summary"}

ssh_target="$remote_host"
if [[ -n "$remote_user" ]]; then
  ssh_target="${remote_user}@${remote_host}"
fi

ssh_opts=(-o BatchMode=yes)
if [[ -n "$ssh_port" ]]; then
  ssh_opts+=(-p "$ssh_port")
fi
if [[ -n "$ssh_identity" ]]; then
  ssh_opts+=(-i "$ssh_identity")
fi

cat "$payload_path" | ssh "${ssh_opts[@]}" "$ssh_target" "$remote_command"
