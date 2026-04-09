# Novel System Convergence and Closeout Blueprint v2

## Goal
- Use macA main repo as the only engineering SSOT.
- Converge duplicate Plane cards into one primary execution card per function.
- Integrate OpenClaw into WritingDesk as a governed writing assistant.
- Add hook-chain and evolution loop as first-class runtime capabilities.

## Core Decisions
1. One function -> one canonical spec -> one primary execution card.
2. OpenClaw runs in governed mode only (snapshot_only or execute_guarded).
3. All assistant operations must emit evidence references.
4. Hook-chain state is queryable and supports unresolved/overdue tracking.
5. Personal deployment mode is default (`DISABLE_AUTH=true`).

## Architecture
```mermaid
graph TD
  U["Personal Author"] --> WD["WritingDesk (M12)"]
  WD --> ASST["OpenClaw Assistant Gateway"]
  ASST --> OCN["OpenClaw Node (macA)"]
  OCN --> TOOLS["RAG/Template/Story/Eval Toolchain"]
  TOOLS --> DT["M1 Data/RAG"]
  TOOLS --> TP["M2 Template"]
  TOOLS --> OR["M3 Orchestrator"]
  TOOLS --> SE["M4 StoryEngine"]
  TOOLS --> EV["M5 Evaluator"]
  TOOLS --> CH["M7 Character"]
  TOOLS --> WB["M8 Worldbook"]
  TOOLS --> DBG["M9 Debug/Trace"]
  TOOLS --> DBQA["M10 DBQA"]
  GOV["M11 Governance/Plane/Evidence"] --> ASST
  GOV --> TOOLS
  HK["Hook Chain Ledger"] --> WD
  HK --> OR
  HK --> EV
  FEED["Evolution Feedback Loop"] --> HK
  FEED --> TP
  FEED --> OR
  FEED --> SE
```

## Milestones
- MS0: canonicalize and dedupe cards.
- MS1: OpenClaw safety boundary and gateway controls.
- MS2: WritingDesk assistant API + panel.
- MS3: hook chain ledger + unresolved hook analytics.
- MS4: evolution feedback loop + rollback-safe tuning.
- MS5: full E2E acceptance (Docker+MySQL + real novel run + UI tests).

## Hard Gates
- `duplicate_primary=0`
- `missing_required_fields=0`
- `assistant_security_gate=PASS`
- `hook_ledger_integrity=PASS`
- `E2E_PASS`
