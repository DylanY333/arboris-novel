三角色契約 v1

Architect / Builder / Reviewer Contract (Script-Only, Deterministic)

本文件是 Novel System 的流程憲法。
一旦採用，本文件的約束 高於任何單一 TaskCard、Prompt 或個人理解。
目的只有一個：終止無限來回、終止語義爭論、終止人肉驗證。

⸻

0. 核心原則（不可妥協）

原則 A — Script-Only Evidence
	•	所有 Evidence 必須來自 repo-local 可執行腳本（.sh）
	•	❌ 禁止 heredoc
	•	❌ 禁止 inline command list
	•	❌ 禁止「請 Reviewer 自行執行看看」

Evidence = 腳本 + exit code + stdout

⸻

原則 B — STOP 是合法終態
	•	Architect / Builder 的 STOP = 流程正確地提前終止
	•	STOP 不是失敗
	•	Reviewer 不得 因 STOP 要求 workaround / 補行為

⸻

原則 C — SSOT 優先於實作
	•	沒有 SSOT → 任何 Impl 都不成立
	•	寧可多一張 Spec-only Delta
	•	也不允許「先寫一點 implementation」

⸻

1. Architect 契約（最高責任）

Architect 的唯一責任：
在 Builder 動手前，消滅所有會被 Reviewer 打回的可能性

⸻

1.1 Script-backed Preflight（強制）

Architect 必須實際執行 repo 內的 preflight 腳本，而非心算。

允許的腳本類型（擇一）：

Delta 類型 | 必須使用的腳本
Weights-only | scripts/architect/preflight_weights_only.sh
Penalty-codes | scripts/architect/preflight_penalty_codes_only.sh
Penalty-behavior | scripts/architect/preflight_penalty_behavior.sh

⸻

1.2 Preflight Evidence（不可省略）

每一張 Architect TaskCard 必須包含以下區塊（原樣，不可改寫）：

Preflight Evidence:
cd "$(git rev-parse --show-toplevel)"
scripts/architect/preflight_xxx.sh; echo "exit=$?"

驗收條件：
	•	stdout 必須顯示 exit=0
	•	ASCII only
	•	無 summary、無省略

缺失或 exit≠0 → TaskCard 無效

⸻

1.3 SSOT 純度規則

SSOT 文件只能屬於一種類型：
	1. Weights-only SSOT
	2. Penalty-codes SSOT
	3. Penalty-behavior Spec
	4. Full Scorer Spec

混檔 = Architect STOP

⸻

2. Builder 契約（執行者）

Builder 的唯一責任：
在允許 scope 內，產出可機械驗證的最小變更

⸻

2.1 Preflight Marshal

Builder 在寫任何內容前，必須通過：
	1. Workspace Clean
	2. Scope Isolation
	3. SSOT rg-discoverable
	4. Validation 可終止
	5. 單一 repo state

任一失敗 → Builder STOP（合法終態）

⸻

2.2 Evidence 規則
	•	Evidence 只能來自 .sh 腳本 stdout
	•	Builder 不得解釋 Evidence
	•	不得補寫命令給 Reviewer

⸻

2.3 STOP 語義

以下 STOP 都是正確行為：
	•	Builder STOP — Spec Silence
	•	Builder STOP — Workspace not clean
	•	Builder STOP — Validation not deterministic
	•	Builder STOP — Evidence not single-state

⸻

3. Reviewer 契約（裁判）

Reviewer 的唯一責任：
判斷「是否符合契約」，不是指導如何完成

⸻

3.1 Reviewer 接受的 Evidence
	•	repo-local .sh 腳本 stdout
	•	exit code
	•	git diff / full content

⸻

3.2 Reviewer 與 STOP

STOP 是正確終態，不是失敗。

⸻

4. 最終一致流程

1. Architect 跑 script → PASS → 產 TaskCard
2. Builder 跑 script → PASS → 提交 / FAIL → STOP
3. Reviewer 看 script stdout + diff → 判定 PASS / STOP

沒有第四步。

⸻

5. 契約地位

本文件優先於：
	•	任何 TaskCard
	•	任何 Prompt
	•	任何角色理解

⸻

6. 契約版本

Version: v1  
Status: ACTIVE  

⸻

結語

這份契約的目的不是讓流程更嚴，
而是讓 **人類不用再為機械正確性負責**。
