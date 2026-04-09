# Novel System vNext Builder Freeze v1

## Status
- Type: Builder freeze source of truth
- Scope: macA-only canonical architecture freeze
- Supersedes for planning purposes: `docs/global_progress_ssot_v1_1.md`
- Does not retroactively rewrite frozen historical artifacts

## Canonical Backbone
- `M1` Ingest / Decomposition
- `M2` Template Layer
- `M3` Orchestrator / RAG
- `M4` StoryEngine
- `M5` Evaluator
- `M6` PromptEngine
- `M7` Character
- `M8` Worldbook
- `M9` Debug / Trace
- `M10` DBQA / Runtime Validation
- `M11` Governance
- `M12` WritingDesk / Dashboard / Longform consumption

## Extension Modules
- `M13` Novel Engine Registry
- `M14` Engine Lab / Experiment Harness
- `M15` Voice Registry
- `M16A` Engine Regression
- `M16B` Narrative QA Bench
- `M17` Narrative Safety / License Guard

## Module Intent
### M13 Engine Registry
- Stores engine packs as executable artifacts, not descriptive tags.
- Each engine pack includes versioning, compatibility, promotion provenance, pressure rules, hook types, and evaluation references.

### M14 Engine Lab
- Productizes the V0-V4 engine experiment path:
  - `V0` baseline trial
  - `V1` single-point repair
  - `V2` signature strengthening
  - `V3` world response
  - `V4` gains/costs/pressure closure
- Proposal-only. No direct canonical writes.

### M15 Voice Registry
- Captures voice, decision order, conflict response order, forbidden behaviors, and forbidden decision patterns.

### M16 Dual Evaluation
- `M16A`: engine activation / engine regression
- `M16B`: narrative quality / user-visible reading quality

### M17 Narrative Safety
- Tracks external reference state from raw to canonical-safe.
- Owns mimicry guard, contamination guard, and provenance eligibility.

## Critical Red Lines
### StoryEngine (`M4`)
- Only approved assets may enter generation.
- Raw notes, scratchpads, Lisa transient comments, reviewer freeform comments, and external raw source text are forbidden.
- The following are forbidden in正文:
  - `【...】` analysis annotations
  - `internal_signal`
  - English analyst sentences
  - shared ending templates
  - repeated bridge/filler paragraphs

### Zero-Token
- `openclaw-zero-token` is a provider adapter, not a truth source.
- It is preferred for selected high-value model steps.
- It must automatically fall back to the system-configured provider path if auth, browser health, schema compliance, or security audit fails.

### Lisa Safety Labels
- `snapshot_only` and `execute_guarded` are Novel System UX aliases.
- They must be mapped to OpenClaw-supported controls rather than described as official OpenClaw native mode names.

## Dual Diagrams
```mermaid
graph TD
  M1["M1 Ingest"] --> M2["M2 Template"]
  M2 --> M3["M3 Orchestrator/RAG"]
  M3 --> M4["M4 StoryEngine"]
  M4 --> M5["M5 Evaluator"]
  M6["M6 PromptEngine"] --> M4
  M7["M7 Character"] --> M4
  M8["M8 Worldbook"] --> M4
  M9["M9 Debug/Trace"] --> M10["M10 Runtime Validation"]
  M10 --> M11["M11 Governance"]
  M12["M12 WritingDesk / Dashboard"] --> M4
  M12 --> M6
  M12 --> M8
  M13["M13 Engine Registry"] --> M4
  M13 --> M6
  M14["M14 Engine Lab"] --> M13
  M14 --> M16A["M16A Engine Regression"]
  M14 --> M16B["M16B Narrative QA"]
  M15["M15 Voice Registry"] --> M7
  M15 --> M4
  M17["M17 Narrative Safety"] --> M6
  M17 --> M11
```

```mermaid
flowchart LR
  M12["M12 主控制台起手"] --> M1["M1 種子 / 奇聞 / 材料 intake"]
  M1 --> M13["M13 選定 engine pack"]
  M13 --> M14["M14 跑 V0-V4 實驗"]
  M14 --> M6["M6 prompt / overlay proposal"]
  M6 --> M8["M8 世界書融合"]
  M6 --> M7["M7 角色卡 / 聲紋"]
  M8 --> M3["M3 route sandbox / orchestration"]
  M7 --> M3
  M3 --> M4["M4 四層大綱 -> 章義務 -> 場義務 -> draft"]
  M4 --> M5["M5 structural / scene / line repair"]
  M5 --> M16A["M16A engine regression"]
  M5 --> M16B["M16B narrative QA"]
  M16A --> M10["M10 UI/API/DB/Narrative UX truth"]
  M16B --> M10
  M10 --> M11["M11 durable output / seal / host lock"]
  M17["M17 safety / license guard"] -.guard.-> M6
  M17 -.guard.-> M4
  M17 -.guard.-> M5
```

## Seed Engine Families
- `ENG-EXPLOSIVE-INVESTIGATION`
- `ENG-RULES-COGNITIVE-SURVIVAL`
- `ENG-COMIC-RULE-DISRUPTION`
- `ENG-EMOTIONAL-STATUS-ASCENT`

These are seed families, not the final closed set. New novels may extend the registry through governed engine-pack proposals.
