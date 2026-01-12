# Factory Workspace Hygiene SSOT v1

## Hard Rules (MUST)

- 不允许在 repo root 创建 .tmp_factory_*
- 临时目录只允许：
  - mktemp -d（优先）
  - 或 <FACTORY_ROOT>/artifacts/tmp/
- .gitignore 必须包含 .tmp_factory_* 与 artifacts/tmp/

## Scope

- Applies to all Factory tooling and Builder workflows in this repo.
- Any temporary file or directory outside the allowed locations is non-compliant.

## Rationale

- Reduce dirty workspace churn that blocks pulls and reviews.

This SSOT freezes the only allowed temporary directory policies for Factory tooling.
