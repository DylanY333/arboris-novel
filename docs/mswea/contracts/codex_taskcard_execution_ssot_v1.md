# Codex TaskCard Execution SSOT v1 (LOCKED)

Status: FROZEN  
Applies to: All Codex executions triggered by TaskCards  
Effective immediately

---

## I. 定义 (Definitions)

**TaskCard**  
一种可执行工程契约，描述一次受控变更。  
TaskCard 的目标不是“生成建议”，而是产出可被 Gate 判定、可被封板的工程工件。

**Codex**  
在本系统中，Codex 的角色等同于：GitHub PR Author（无合并权限）  
Codex 可以写文件，但永远没有执行、合并、发布的权限。

**Factory / Git Station**  
等同于：CI + Merge Queue + Release System

---

## II. Codex 执行姿态 (Execution Modes)

Codex 必须且只能声明一种执行姿态。  
未声明或声明错误 → 任务无效。

### MODE = TASKCARD_EXEC_IMPL

用途：实现型任务（代码 / 脚本 / guard / runbook）

**Allowed**
- 仅限 TaskCard Scope Lock 中明确列出的路径
- scripts/**
- docs/**
- tools/**
- tests/**（若在 Scope Lock 内）

**Forbidden（任何触碰即 FAIL）**
- task_registry/**
- decision_inbox/**
- decision_outbox/**
- *.ready.json
- seal_requests/**
- 任何未列入 Scope Lock 的路径
- 任何 git / chmod / pytest / 执行行为（由人或 CI 执行）

**Mandatory Outputs**  
Codex 必须输出且仅输出：
1. File path list（完整、无遗漏）
2. Unified diffs（一文件一 diff）
3. Out-of-band execution plan  
   - 列出 guard 命令  
   - 每条 guard 的 expected stdout key lines

只给 diff、不给文件视为不完整产出。

### MODE = TASKCARD_EXEC_GOV_SSOT

用途：治理 / SSOT / 合约冻结类任务

**Allowed**
- docs/**
- openspec/**
- contracts/**
- governance / SSOT 文件

**Forbidden**
- scripts/**
- tools/**
- decision_inbox/**
- *.ready.json
- 任何 runtime / execution 逻辑

**Mandatory Outputs**  
同 TASKCARD_EXEC_IMPL，但不得包含任何可执行文件。

### MODE = REGISTRY_INGEST_PLAN

用途：录入 Task Map / Roadmap（规划态）

**Allowed**
- task_registry/**

**Forbidden（零容忍）**
- scripts/**
- tools/**
- docs/**
- decision_inbox/**
- *.ready.json
- guards / runbooks / code

**Hard Rules**
- 所有任务必须：
  - status = PLANNED
  - executable = false
- Registry 中的任务永远是“死的”
- Registry 变更不得触发 Factory daemon

---

## III. 核心硬规则 (Hard Rules)

**Rule 1 — Scope Lock 是唯一合法写入边界**
- Codex 只能写 TaskCard Scope Lock 内文件
- 写入任何 Scope Lock 外路径 → FAIL

**Rule 2 — 禁止触发执行**

以下路径在任何非执行阶段永久禁止 Codex 写入：
- decision_inbox/**
- decision_outbox/**
- *.ready.json
- seal_requests/**

Codex 只能“准备执行材料”，不能点火。

**Rule 3 — 跑偏不是提醒问题，是失败问题**
- 任何越界
- 任何漏文件
- 任何私自生成 ready.json
- 任何混写 registry + runtime

→ 任务直接判定 FAIL，不得补救

---

## IV. Gate 责任划分（机器化）

Codex 不负责自检，只负责产出。

以下由 Gate / CI 负责：
- Scope Guard（路径白名单）
- Forbidden Path Guard
- Output Contract Guard（是否有完整三段输出）
- Clean Workspace Guard（如 FACTORY-072）

没有任何“人工理解”步骤。

---

## V. 与 GitHub 的等价关系（不可更改）

本系统 | GitHub
---|---
Codex | PR Author
TaskCard | Pull Request
Guards | CI Checks
Factory / Git Station | Merge Queue
Tag | Release

Codex 永远不是 Maintainer。

---

## VI. 封板宣言（Seal Statement）

自本 SSOT 起，  
Codex 的职责被永久冻结为“受控变更器”。

任何“多做一步”“顺手帮你跑一下”“我顺便生成个 ready.json”  
一律视为违规行为。

---

## VII. 版本信息

- SSOT ID: codex_taskcard_execution_ssot_v1
- Status: LOCKED
- Breaking change: Yes（替代所有旧 Codex 行为约定）
- Next change allowed: v2（仅在系统形态改变时）
