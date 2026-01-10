# Factory Registry SSOT v1

## Purpose
Define the single source of truth for AI factory project registration.

## Schema (MUST)
factory_root: string            # 例如 ~/Dev/MSWEA-Factory
projects:
  - project_id: string          # 唯一
    repo_root: path             # 原始 repo（只读/开发）
    git_station_root: path      # 唯一 git writer
    artifacts_root: path        # ledger/snapshot/inbox/audit
    remote: string
    default_branch: string
    status: active|paused

## Example (ABSOLUTE PATHS)
factory_root: /Users/you/Dev/MSWEA-Factory
projects:
  - project_id: novel-system
    repo_root: /Users/you/Dev/Projects/arboris-novel-v1.1.0-enhanced
    git_station_root: /Users/you/Dev/GitStation/novel-system
    artifacts_root: /Users/you/Dev/MSWEA-Factory/artifacts/novel-system
    remote: bshare
    default_branch: main
    status: active
