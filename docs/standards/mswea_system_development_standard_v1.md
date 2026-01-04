# MSWEA System Development Standard v1 (PSP/SDP)

## 1) 全盘 Task Map（Top-down）

### Phase 0 — SSOT 先行（Blueprint + Contracts + 程序标准）
目标：没有这一层，并行与离席会漂移。

- P0-000｜MSWEA-BLUE-001 — Mini SWE Agent vNext Blueprint SSOT v1（Spec-only）
  - 交付：系统意图、非目标、原则、架构、模式（Interactive/Autonomous）、DoD、风险
  - 依赖：无
  - 验收：单一 SSOT 文件可引用、不可歧义
- P0-010｜MSWEA-CON-001 — TaskCard Ingest Contract v1（Spec-only）
  - 定义：TaskCard 最小字段集、解析规则、错误分类
- P0-011｜MSWEA-CON-002 — Project Adapter Interface v1（Spec-only）
  - 定义：repo root、commands、artifact paths、PASS 定义、permissions
- P0-012｜MSWEA-CON-003 — Evidence Pack Contract v2（Spec-only）
  - 定义：patch/stdout/status/handoff 固定路径与格式、ONE command 重放
- P0-013｜MSWEA-CON-004 — Task Isolation Contract v1（Spec-only）
  - 定义：worktree/branch/venv/cache namespace 规则、清理规则
- P0-014｜MSWEA-CON-005 — Task State Machine Contract v1（Spec-only）
  - 定义：QUEUED/RUNNING/PASS/FAIL/BLOCKED/NEEDS_REVIEW/ABORTED
  - 必含：BLOCKED 分类字典（缺权限/外部依赖/冲突/不确定）
- P0-015｜MSWEA-CON-006 — Multi-Task Coordination Schema v1（Spec-only）
  - 定义：parallel_groups/mutex_groups/dependencies/priority/timeout_policy
- P0-016｜MSWEA-CON-007 — Handoff Packet Contract v1（Spec-only）
  - 定义：交接包字段（last_cmd, stdout_ref, patch_ref, next_steps, blockers）
- P0-020｜MSWEA-STD-001 — System Development Standard v1（本文件）
  - 交付：标准流程、角色责任、DoD、Evidence 规范、Scope/Stop 规则、并行规则

### Phase 1 — Core MVP（能跑起來、能并行 2–3 张卡）
目标：可并行推进，且证据可重放。

- P1-100｜MSWEA-CORE-001 — Task Queue v1（Impl）
  - 交付：任务清单、状态落盘、可恢复
  - 验收：重启后不丢状态；每个任务都有 artifacts 目录
- P1-101｜MSWEA-CORE-002 — Scheduler v1（Impl）
  - 交付：按协调 schema 排程；mutex/dep 生效
  - 验收：同 mutex 组不并行；dep 未满足不启动
- P1-102｜MSWEA-CORE-003 — Workspace Manager v1（Impl）
  - 交付：worktree 建立/切换/回收，venv namespace
  - 验收：并行 3 个任务互不污染
- P1-103｜MSWEA-CORE-004 — Artifact Store v1（Impl）
  - 交付：固定路径写入 patch/stdout/status/handoff
  - 验收：符合 Evidence Pack Contract v2
- P1-104｜MSWEA-CORE-005 — Worker Pool v1（Impl）
  - Builder Worker：执行 adapter 提供的 build/guard 命令
  - Verifier Worker：独立重跑 ONE command
  - 验收：PASS/FAIL/BLOCKED 状态机正确落盘

Phase 1 最小离席能力：失败也要产出 handoff + blockers 分类。

### Phase 2 — Novel System Adapter（先对接你的主项目）
目标：把 guards/evidence pack/PR drafter 串进 vNext。

- P2-200｜MSWEA-ADP-NS-001 — Novel System Adapter v1（Spec+Impl）
  - 交付：canonical root、guard 命令集合、evidence_pack 命令、permissions allowlist
- P2-201｜MSWEA-INT-NS-001 — TaskCard → Guard Pipeline（Impl）
  - 交付：TaskJob 能直接跑到 guard evidence pack、产出 artifacts
- P2-202｜MSWEA-INT-NS-002 — PR Drafter Hook（Impl，可选）
  - 交付：成功任务自动 draft PR（或复用既有 NS-AUTO-003）

### Phase 3 — Autonomous Mode（人类离席不中断）
目标：人不在也能推进或至少落到可裁决状态。

- P3-300｜MSWEA-AUTO-001 — Autonomous Runbook v1（Impl）
  - 交付：无人值守允许操作边界
  - 验收：遇不确定直接 BLOCKED + handoff
- P3-301｜MSWEA-AUTO-002 — Failure Policy Engine v1（Impl）
  - 交付：重试/降级/中止/转人工规则
  - 验收：FAIL 不会死循环；有最大重试与冷却
- P3-302｜MSWEA-AUTO-003 — Observation/Heartbeat v1（Impl）
  - 交付：progress log、心跳、阻塞统计
  - 验收：回归时可快速理解状态
- P3-303｜MSWEA-AUTO-004 — Compounding Memory Policy v1（Impl）
  - 交付：FAIL → 规则 → 写回 policy
  - 验收：同类错误下次可被机械拦截/提示

### Phase 4 — 跨新项目移植（Generalize）

- P4-400｜MSWEA-ADP-GEN-001 — Adapter Template Pack v1（Spec）
  - 交付：新项目填 adapter spec 即可接入
- P4-401｜MSWEA-CORE-EXT-001 — Multi-Repo Queue v1（Impl，可选）
  - 交付：任务队列可混跑不同 repo（依 adapter 隔离）

## 2) 系统开发标准（System Development Standard v1）

### 2.1 系统意图（SSOT）
- 唯一目的：把多张 TaskCard 变成可并行的 TaskJob，并以可重放证据链推进到可裁决状态。
- 未落到 artifacts/evidence 的“口头完成”一律视为未完成。

### 2.2 两种运行模式

**Interactive Mode（人在场）**
- 工具：VSCode + Codex / ChatGPT
- 允许：快速迭代、局部测试、人工裁决

**Autonomous Mode（人离席）**
- 工具：Runner（CI/排程/daemon）+ repo artifacts
- 原则：遇到不确定 → BLOCKED → 产 handoff，不得 silent switch，不得扩 scope

### 2.3 并行单位与隔离
- 并行单位：TaskJob（= TaskCard）
- 必须隔离：worktree、venv、cache namespace
- 同一 mutex_group 任务不得并行；dependencies 未满足不得启动

### 2.4 固定输出（每张卡必交付）
每个 TaskJob 必须输出以下四件套（缺一 FAIL）：
1. changes.cached.patch
2. evidence.stdout
3. status.json
4. handoff.json（PASS 也要有，至少记录 last_cmd）

### 2.5 Evidence（证据）硬规则
- Evidence 必须可由 ONE command 重放得到同样结论（PASS/FAIL）
- stdout 必须原样保存到文件，禁止只贴截断片段
- Verifier Worker 必须能在独立流程重跑（避免自证）

### 2.6 Scope / STOP 硬规则
- 任务执行前必做 scope guard（文件清单、tracked+untracked）
- 任何越界修改：立即 STOP，状态标记 ABORTED_SCOPE_VIOLATION，产 handoff

### 2.7 FAIL / BLOCKED 分流标准
- FAIL：命令执行完成但结果不符合 DoD
- BLOCKED：需要外部决策/权限/依赖

### 2.8 Definition of Done（DoD）
任务被标记 PASS 的必要条件：
- scope 合规
- evidence 可重放且 exit=0
- artifacts 四件套齐全
- 若 adapter 规定附加 gate，必须 PASS

### 2.9 Compounding Memory（不二过）
- 每次 FAIL 必须生成一条 Prevent-Repeat Rule（短句 + 触发条件 + 对应 guard 点）
- 规则必须落 repo（policy 文件），不得只存在对话中
