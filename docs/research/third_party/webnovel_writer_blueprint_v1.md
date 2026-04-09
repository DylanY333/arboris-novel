# Novel Writer Pipeline 架构蓝图 v1

## 1. 蓝图目标
给出自研 Writer Pipeline 的系统边界、模块分工、关键数据流与治理闸门，作为实现与评审基准。

## 2. 系统边界
- In-Scope（主仓自研）
  - WritingDesk 任务入口
  - StoryEngine 状态机编排
  - NovelMemory 状态与回执
  - Ingest/RAG 检索策略
  - Evaluator 质量审查
  - W3 治理闸门与失败回执
- Out-of-Scope（仅参考，不集成源码）
  - 第三方 GPL 仓库的脚本与提示词实现

## 3. 逻辑架构图
```mermaid
flowchart LR
  WD["WritingDesk"] --> SE["StoryEngine Pipeline Orchestrator"]
  SE --> CTX["Context Builder (Ingest + NovelMemory)"]
  CTX --> RET["Retrieval Policy (Hybrid/BM25)"]
  RET --> GEN["Chapter Generator"]
  GEN --> EV["Evaluator"]
  EV --> MM["NovelMemory Mutation"]
  MM --> RCPT["Mutation Receipt Store"]
  SE --> OBS["Observability + Step Trace"]
  SE --> GOV["W3 Governance Gates"]
  GOV --> CI["Compliance/SBOM/Release Gate"]
```

## 4. 流程蓝图（单章节）
1. WritingDesk 提交 `writer_pipeline_request_v1`。
2. StoryEngine 建立 task 与 step 状态。
3. Context Builder 拉取大纲、记忆、最近章节摘要。
4. Retrieval Policy 评估依赖健康并选择策略。
5. 生成章节草稿并进入 Evaluator。
6. 通过后写入 NovelMemory，并产生 `memory_mutation_receipt_v1`。
7. 更新可观测事件与任务终态。
8. 任一步失败则走恢复分支并生成 failure receipt。

## 5. 核心契约蓝图
- `writer_pipeline_request_v1`
  - 字段：task_id, chapter_id, mode, constraints, requested_by
- `writer_pipeline_state_v1`
  - 字段：task_id, current_step, step_owner, heartbeat_at, retry_count, artifacts
- `retrieval_policy_v1`
  - 字段：strategy, fallback_chain, reason_code, dependency_health
- `memory_mutation_receipt_v1`
  - 字段：entity, before_hash, after_hash, backup_ref, rollback_token, status
- `writer_ops_receipt_v1`
  - 字段：operation, started_at, finished_at, result, evidence_paths

## 6. 治理与闸门
- Gate-A：依赖溯源证据闸门（repo/commit/license/hash）
- Gate-B：SBOM 基线闸门（版本、生成时间、commit 绑定）
- Gate-C：恢复一致性闸门（checkpoint + artifact 完整性）
- Gate-D：状态写入闸门（备份存在 + 原子写入 + 回执生成）

## 7. 故障与恢复蓝图
- 故障类型
  - 外部检索依赖失败
  - 步骤超时或中断
  - 状态写入失败
  - 契约校验失败
- 恢复策略
  - 检索降级（Hybrid -> BM25）
  - 从最近有效 checkpoint 恢复
  - 回滚到 last known good state
  - fail-closed 并上报治理回执

## 8. 可观测性蓝图
- 事件维度
  - task lifecycle：start/resume/fail/success
  - step lifecycle：started/completed/failed/retried
  - retrieval lifecycle：selected/degraded/reason
  - mutation lifecycle：attempted/committed/rolled_back
- 核心指标
  - 章节成功率、恢复成功率、降级触发率、回滚率、平均步骤耗时

## 9. 落地顺序
1. 先落契约与 gate skeleton（P0）。
2. 再落恢复与降级（P1）。
3. 最后做漂移检测与看板（P2）。
