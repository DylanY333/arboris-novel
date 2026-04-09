# PRD｜OpenClaw 作為 Novel System 開發助理（雙機：MAC_A_FACTORY × MAC_B_PLANE）

Version: v1.0  
Date: 2026-02-28  
Owner: 子豪（CEO / PM）  
System Boundary（SSOT）:
- MAC_A_FACTORY = 執行面（編碼/測試/git/產物）
- MAC_B_PLANE = 治理面（Gateway/證據封包/Plane）

---

## 0. 一句話定義（Pyramid Apex）

把 OpenClaw 變成「受治理的遠端執行層」：
由 MAC_B_PLANE 統一接入（Gateway + Plane），把可執行工作安全地派發到 MAC_A_FACTORY，並以 **SSOT + workspace clean gate + evidence packet** 的方式把每次執行變成可稽核、可回放、可導入 Plane 的開發閉環。

---

## 1) 背景與問題（第一性原理拆解）

### 1.1 核心目標（不可再拆）
1. Novel System 能長期演進：任務多、跨度大、對話容易飄移，需要“機械化收斂”。
2. Factory 治理：SSOT、證據、護欄、一次做完、可回溯。
3. 雙機隔離：MAC_A 寫/跑/改；MAC_B 記錄/協調/Plane。
4. 離席仍能推進：把“討論”轉成“可執行、可驗證、可回寫”。

### 1.2 現狀痛點
- VSCode/Codex/UI 互動多、批准多、上下文飄移，難形成穩定批量流水線。
- 遠端執行缺少治理（clean/SSOT/evidence）會變成不可控黑箱腳本。
- 跨網連接（LAN IP 變動、明文 ws 風險）會讓節點連線不穩且不安全。

---

## 2) 解法總覽（Solution Overview）

### 2.1 核心架構（已落地的最小閉環）
- MAC_B_PLANE = OpenClaw Gateway（控制面） + Plane（狀態面）
- MAC_A_FACTORY = OpenClaw Node（執行面）
- 連線採用 Tailscale MagicDNS + SSH Tunnel：
  - MAC_B Gateway：ws://127.0.0.1:18789（loopback）
  - MAC_A Tunnel：127.0.0.1:18790 -> MAC_B:127.0.0.1:18789
  - MAC_A Node：--host 127.0.0.1 --port 18790 --display-name MAC_A_FACTORY
- Gateway loopback + token auth，避免裸奔；Node 执行受 allowlist/approvals 控制。

### 2.2 OpenClaw 在流程中的定位
OpenClaw ≠ 取代 Factory；它是 Factory 的「受控執行驅動器」：
- Factory 是 SSOT/TaskMap/Guards/Evidence 的“憲法”
- OpenClaw 提供：
  - 可治理的远端执行（system.run / system.which）
  - 可治理的浏览器能力（browser caps）
  - 可治理的 skills（但必须白名单、审计、隔离）

---

## 3) 角色與使用情境（Personas & Use Cases）

### 3.1 角色（最终分工）
- CEO（ceo）：决策/收敛/取舍；不执行
- Operator（operator）：唯一执行者（派发到 MAC_A、codex、证据封包、Plane outbox）
- Reviewer（reviewer）：验收者（只读证据、守门）
- Ops（ops，可选）：运维/健康检查/备份；不写业务代码
- Architect（architect，可选）：读码/设计；不执行

### 3.2 典型用例
1) SSOT 风格远端 smoke：确认 clean、跑 guard、输出 evidence
2) 批量任务执行：按 TaskCard 执行 lint/test/build，并自动 evidence
3) Novel System 研发：从方案→落 repo 实作→guards→evidence→Plane
4) WeChat 知识采集（路线A）：MAC_B 派发 MAC_A 采集/抽取/转写→产出 outbox→入 RAG/Plane

---

## 4) 功能需求（Functional Requirements）

### FR-1｜雙機拓撲固定化（SSOT）
- MAC_A_FACTORY：执行/改动
- MAC_B_PLANE：调度/证据/Plane
- Gateway 必须可识别唯一 node（MAC_A_FACTORY），支持 nodes status/describe/run。

### FR-2｜遠端執行標準模板（SSOT + clean gate + exit code）
执行前必须输出：
- SSOT_REPO / SSOT_BRANCH / SSOT_COMMIT
- workspace clean（含 untracked）；dirty 则 fail（建议 exit 90）
执行后必须输出：
- stdout/stderr 固化
- exit code 可解析
- evidence JSON 写入 `~/plane_import/handoff_outbox/`

### FR-3｜遠端執行安全（allowlist + ask=off）
- Node 端：security=allowlist，ask=off
- allowlist 覆盖最小工具集（git/python3/ssh/rsync/…）
- allowlist 来源文件可备份/审计/回滚（exec-approvals.json / approvals get）

### FR-4｜开机即进入可工作状态（LaunchAgents）
MAC_B：
- gateway LaunchAgent supervised
- healthcheck：gateway probe + nodes status
MAC_A：
- tunnel LaunchAgent supervised（MagicDNS）
- node LaunchAgent supervised（port=18790）
- env 注入 OPENCLAW_GATEWAY_TOKEN
- 快速验证：curl 127.0.0.1:18790 返回 200 + node status

### FR-5｜Plane Evidence Packet（MAC_B-only）
- 每次 Task Run 必须写 evidence JSON 到：
  `~/plane_import/handoff_outbox/oc_evidence.<JOB_ID>.<ts>.json`
- evidence 至少包含：
  - job_id、created_at
  - ok_log / dispatch_stdout 路径
  - sha256（ok_log/stdout）
- 失败也必须产出（fallback）

---

## 5) 非功能需求（NFRs）

### NFR-1｜安全基线（必须）
1) Gateway 必须 auth（token/password），默认 loopback
2) 远端连接必须加密：Tailscale/VPN 或 SSH tunnel
3) Node 严格 allowlist（最小权限）
4) 月度升级窗口 + 证据化升级

### NFR-2｜稳定性
- 服务 supervised（launchd），可自愈（restart）
- 具备排障签名：port conflict / lock timeout / unauthorized / pairing required

### NFR-3｜可审计
每次 run 必有：
- SSOT 指纹
- clean gate 证据
- stdout + exit
- evidence JSON（Plane 可导入）

---

## 6) 关键工作流（End-to-End）

### WF-0｜每天开机
1) MAC_B：gateway status/probe OK
2) MAC_A：tunnel running，curl 127.0.0.1:18790 OK
3) MAC_A：node running（port=18790）
4) MAC_B：nodes status Connected:1

### WF-1｜一次 governed dispatch（v4.3）
1) operator 创建 TaskCard（必须包含 ALLOW_FILES）
2) v4.3 执行：
   - preflight：target file exists
   - preflight：repo clean
   - push taskcard
   - run runner（headless codex exec）
   - reviewer guard：
     - no untracked
     - only allow files in ALLOW_FILES changed
   - evidence：primary 或 fallback outbox
3) reviewer 根据 stdout/evidence 验收
4) operator 回滚 demo 或提交正式变更（按 TaskCard）

---

## 7) 方案边界（Non-goals）
- 不暴露公网明文 ws
- 不默认启用第三方 skills（必须审计/隔离）
- 不让 CEO/Reviewer 拥有执行权

---

## 8) 风险与对策（Risks / Mitigations）

### R-1｜skills 供应链风险（高）
- 对策：只装少量必要 skills；VirusTotal flagged 默认隔离；先 audit 后启用；执行权集中 operator

### R-2｜allowlist 绕过/执行面漏洞（高）
- 对策：用 nodes invoke system.run(command[]) 做探针；避免 rawCommand mismatch；关键动作有证据化

### R-3｜跨网稳定性（中）
- 对策：MagicDNS + SSH tunnel；保持 keepalive；端口冲突有 runbook

### R-4｜审批 UI 不可用（中）
- 对策：ask=off + allowlist；runner headless；必要时用 invoke-safe 探针

---

## 9) Milestones
- M0：双机连通 + node connected + allowlist OK（已完成）
- M1：dispatch v4.3 + reviewer guard + evidence outbox（已完成/收口）
- M2：skills packs 固化（operator/ceo/reviewer/ops/architect）（进行中）
- M3：Plane integration（读 task map + auto-runner）（规划中）
- M4：WeChat ingest（路线A）（规划中）

---

## 10) Skill 策略（最终版）

### 10.1 Agent × Skills（摘要）
- ceo：ns_ceo_runbook（决策-only）
- operator：
  - 自建：ns_codex_dispatch_v4、ns_plane_evidence_v1、ns_healthcheck_v1、ns_node_invoke_safe
  - 外部白名单：deepwiki、config-guardian、openclaw-backup-safe、security-audit、skill-audit、glitchward-shield
  - flagged：默认 quarantine（taskr/openclaw-skills-security-checker/skill-reviewer）
- reviewer：ns_reviewer_audit + 只读审计类
- ops（可选）：ns_healthcheck_v1 + backup-safe + config-guardian
- architect（可选）：deepwiki + summarize（只读）

### 10.2 Skills 安装/启用规则
- install 前：search + login/whoami + 审计
- VirusTotal flagged：默认 quarantine，不启用
- workspace 优先级：operator workspace 私有优先，避免污染全局

---

## 11) 附录（Runbook / Output Contract）

### A) 关键输出目录
- MAC_B：
  - reports：`~/.openclaw/workspace-operator/reports/<TS>/`
  - outbox：`~/plane_import/handoff_outbox/`
  - jobs：`~/oc_jobs/<JOB_ID>/`
- MAC_A：
  - jobs：`~/oc_jobs/<JOB_ID>/`
  - WeChat inbox/outbox（路线A）：`~/WeChat_Inbox` / `~/WeChat_Outbox`

### B) Evidence 最小 schema（openclaw_evidence_v1）
- kind, job_id, created_at
- paths: ok_log, dispatch_stdout
- sha256: ok_log, dispatch_stdout
- 写入 `handoff_outbox`

### C) 健康检查
- 使用 ns_healthcheck_v1 生成 healthcheck.*.txt，写入 reports，并在 runbook/final report 记录最新路径

---

## 12) WritingDesk Assistant Contract（v1）

### openclaw_assistant_request_v1
- project_id: string
- novel_id: string
- chapter_id: string
- scene_id: string
- intent: outline | draft | rewrite | hook_repair
- payload_v3_ref: string
- constraints: object
- safety_mode: snapshot_only | execute_guarded

### openclaw_assistant_response_v1
- assistant_plan: object
- prompt_blocks: array
- tool_calls: array
- risk_flags: array
- hook_actions: array
- evidence_ref: string

### assistant_runtime_policy_v1
- tool_whitelist: system.run, system.which, browser.navigate, browser.snapshot
- fail_closed: true
- breaker: enabled
