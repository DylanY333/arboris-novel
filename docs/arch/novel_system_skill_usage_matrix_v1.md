# Novel System Skill Usage Matrix v1

Generated at: `2026-03-17T13:38:38Z`

This matrix is the operating manual for the 12-skill ladder. It references the active repo truth, not Plane evidence, and keeps release behavior aligned with the phased skill ladder plan.

Core truth inputs:
- `docs/arch/novel_system_full_landscape_blueprint_v1.md`
- `docs/ssot/novel_system_capability_landscape_v1.json`
- `docs/arch/novel_system_architecture_atlas_v1.md`
- `docs/taskmaps/novel_system_expanded_taskmap_v1.json`
- `docs/ssot/novel_system_module_code_prompt_map_v1.json`
- `docs/ssot/novel_system_runtime_docker_truth_v1.json`

## Mode Rules

- `blocked_mode`: emit only blocked reasons and unmet prerequisites; no verdicts, corrective cards, or memory writes.
- `advisory_mode`: emit findings/signals/recommendations only; cannot gate release or write canonical memory.
- `authoritative_mode`: may emit gating verdicts and corrective-card recommendations, but only under the mode contract.

## Cross-Family Dependency Rule

- A downstream family `SPEC-*` card unlocks only from predecessor family QA truth.
- The authoritative predecessor is `QA-<FAMILY_ID>-IMPL-v1` / `qa_sealed`, not the parent tracking card.
- If a generated dependency points at the predecessor parent card instead of QA truth, treat the batch as invalid and regenerate before promotion.
- Within the same promotion wave, `SPEC-*` cards are strictly chained by predecessor QA truth in wave order.

## Layer Usage

| Skill | Layer | Wave | Default Mode | Use Before | Do Not Use When |
| --- | --- | --- | --- | --- | --- |
| `novel-system-repo-truth-scanner` | `L1` | `Wave B` | `authoritative` | architecture claims; module coverage claims; taskmap ownership changes | You already have a current repo truth scan and only need caller/callee graph detail.; You are judging narrative quality rather than repository structure. |
| `novel-system-prompt-reality-checker` | `L1` | `Wave B` | `authoritative` | prompt governance changes; prompt-root refactors; anti-AI-taste prompt claims | You need stage-level prompt tracing across the pipeline; use Prompt Usage Tracer instead.; You only need a narrative quality opinion with no prompt-governance claim. |
| `novel-system-docker-truth-auditor` | `L1` | `Wave B` | `authoritative` | deploy claims; runtime canonical prompt claims; image parity claims | You only need code graph exploration with no container/runtime contract claim.; You need browser/UI truth instead of deploy/runtime truth. |
| `novel-system-module-reverse-index-fixer` | `L1` | `Wave B` | `authoritative` | module ownership claims; reverse lookup debugging; taskmap owner repair | Locator core has not passed its dedicated release gate.; You only need a broad repo inventory rather than precise ownership mapping. |
| `novel-system-pipeline-link-verifier` | `L2` | `Wave C` | `advisory` | runtime chain claims; product iteration planning; gap triage for novel_decomp | L1 repo truth or locator truth is still red.; You only need a static list of files rather than link proof. |
| `novel-system-taskmap-consistency-checker` | `L2` | `Wave C` | `advisory` | task planning; backlog cleanup; runtime gap prioritization | The taskmap is not the object of analysis.; Repo truth and locator truth are not available yet. |
| `novel-system-legacy-dependency-detector` | `L2` | `Wave C` | `advisory` | legacy cleanup; cutover readiness claims; doc navigation cleanup | You only need to list legacy files without checking active consumers.; Replacement sources are not yet defined in the legacy matrix. |
| `novel-system-prompt-usage-tracer` | `L2` | `Wave C` | `advisory` | prompt refactors; anti-AI-taste claims; stage-level governance review | You only need canonical/reference-only classification without usage tracing.; Lower-layer prompt reality or module index truth is unresolved. |
| `novel-system-narrative-quality-evaluator` | `L3` | `Wave D` | `blocked` | revision planning; quality triage; go/no-go content review | Docker truth, prompt truth, or pipeline truth is unresolved.; You need final artistic judgment instead of evidence-bound quality signals. |
| `novel-system-story-pipeline-simulator` | `L3` | `Wave D` | `blocked` | story pipeline debugging; handoff gap triage; pre-UI flow validation | Lower-layer pipeline truth is unresolved.; You need browser/UI truth rather than stage simulation. |
| `novel-system-context-drift-detector` | `L3` | `Wave D` | `blocked` | cross-stage debugging; story/evaluator mismatch review; context pack tuning | Prompt truth or pipeline truth is unresolved.; You need evidence creation rather than drift comparison. |
| `novel-system-multi-agent-audit` | `L3` | `Wave D` | `blocked` | release-board style review; cross-skill hardening gate; corrective-card planning | Lower-layer reports are missing or only advisory where authoritative evidence is required.; You expect the audit to generate new evidence or new truth claims. |

## Recommended Trigger Sentences

- `novel-system-repo-truth-scanner`: Use $novel-system-repo-truth-scanner before claiming what exists in the Novel System repo.
- `novel-system-prompt-reality-checker`: Use $novel-system-prompt-reality-checker before saying a prompt asset is canonical or runtime-consumed.
- `novel-system-docker-truth-auditor`: Use $novel-system-docker-truth-auditor before making any Docker or runtime-environment claim.
- `novel-system-module-reverse-index-fixer`: Use $novel-system-module-reverse-index-fixer when a file, prompt, or test must be mapped to its owning module.
- `novel-system-pipeline-link-verifier`: Use $novel-system-pipeline-link-verifier before claiming a runtime chain is connected end to end.
- `novel-system-taskmap-consistency-checker`: Use $novel-system-taskmap-consistency-checker before trusting or editing the expanded taskmap.
- `novel-system-legacy-dependency-detector`: Use $novel-system-legacy-dependency-detector before claiming a legacy input has been fully retired.
- `novel-system-prompt-usage-tracer`: Use $novel-system-prompt-usage-tracer when declared prompt truth is not enough and you need stage-level usage evidence.
- `novel-system-narrative-quality-evaluator`: Use $novel-system-narrative-quality-evaluator only after lower-layer truth is green and you need revision-oriented quality signals.
- `novel-system-story-pipeline-simulator`: Use $novel-system-story-pipeline-simulator to test whether the main writing spine can hand off clean stage payloads.
- `novel-system-context-drift-detector`: Use $novel-system-context-drift-detector only when lower-layer truth is green and you need signal-level drift detection.
- `novel-system-multi-agent-audit`: Use $novel-system-multi-agent-audit after lower-layer reports exist and you need an architecture-board style synthesis.

## Mainline and Prompt Anchors

The skill ladder must stay aligned with the active runtime spine rather than family names alone:

1. `ns.writingdesk`
2. `ns.orchestrator`
3. `ns.prompt_engine`
4. `ns.story_engine`
5. `ns.evaluator`
6. `ns.writingdesk` feedback

Canonical outline assets:
- `backend/prompts/outline.md`
- `knowledge_hot_core/outline/*`

Canonical prose assets:
- `backend/prompts/writing.md`
- `backend/prompts/screenwriting.md`
- `knowledge_hot_core/scene/*`
- `knowledge_hot_core/technique/*`

Cross-cutting de-AI-taste pressure assets:
- `backend/prompts/golden_lines.md`
- `backend/prompts/hooks_top3.md`
- `backend/prompts/skill_tree.md`
- `knowledge_hot_core/revision/*`

Important status anchors for fixtures:
- `ns.data_ingest:novel_decomp` remains a runtime gap / partial chain.
- `ns.dbqa` is surfaced/proven and does not own prompt assets.
- `backend/prompts/220个/*` remains `reference_only`.
- `sandbox` is operational guard infrastructure, not a surfaced product module.
