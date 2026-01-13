# Codex Failure Is Final Policy v1

Status: LOCKED  
SSOT ID: codex_failure_policy_v1  
Breaking change: Yes

---

## Purpose

Codex 失败即任务失败，禁止任何“解释性补救”。

---

## Rules

- FAIL 的 TaskCard 不得追加说明
- FAIL 的 TaskCard 不得要求人工理解
- FAIL 的 TaskCard 不得请求“再跑一次”
- 唯一合法行为：新开 TaskCard

---

## Non-Goals

- 不涉及 retry 机制
- 不涉及异常分类
