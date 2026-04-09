# Novel System vNext Test Matrix v1

## Purpose
This is the canonical Builder-facing QA matrix for the vNext freeze. It defines the minimum truth tests for architecture, engine routing, content quality, Lisa/OpenClaw integration, macA-only locks, and release gates.

## Categories
- `AT` Artifact Truth
- `ENG` Engine Registry / Engine Lab
- `CQ` Content Quality
- `UI` Real UI Human Flow
- `UX` Narrative UX Truth
- `LOCK` Authority / Host Lock
- `RC` Release / Cutover

## Test Cases
### Artifact Truth
- `AT-001`
  - Worldbook, character, outline, review, and prompt-governance natural-language fields must be Chinese.
- `AT-002`
  - `selected_branch_id`, `chapter_count`, `word_count`, and `chapter_functions` must agree across story, review, and board artifacts.

### Engine Contracts
- `ENG-001`
  - Every longform run must bind exactly one `engine_id`.
- `ENG-002`
  - `M14` outputs are proposal-only and may not directly write canonical truth.
- `ENG-003`
  - `M13` engine packs must expose `engine_version`, `compatibility_matrix`, `promotion_source`, and `reader_effect_rubric_ref`.
- `ENG-004`
  - `openclaw-zero-token` adapter must emit `provider_adapter_id`, `auth_state`, `auth_freshness`, `browser_session_health`, `schema_compliance_status`, `security_audit_status`, and `fallback_receipt`.

### Content Quality
- `CQ-001`
  - Fifteen-chapter outputs must not reuse `chapter_function`.
- `CQ-002`
  - Story text must not contain `【...】`, `internal_signal`, or English analysis sentences.
- `CQ-003`
  - Endings and rhetorical scaffolds must not be cloned across chapters.

### Real UI Human Flow
- `UI-001`
  - User can start from dashboard and reach:
    - inspiration
    - outline
    - Prompt Studio
    - worldbook fusion
    - longform workspace
  - each flow must return to dashboard
- `UI-002`
  - Prompt Studio completes search, filter, edit, proposal, approve, and rollback.
- `UI-003`
  - Lisa completes `prompt_review` and `hook_repair`, with visible `risk`, `evidence`, `rollback`, and `safety_mode`.

### Narrative UX Truth
- `UX-001`
  - `engine_id`, `engine_version`, `selected_branch_id`, `chapter_obligation_id`, `scene_obligation_id`, `prompt_verdict_id`, and `voice_registry_version` must match across:
    - dashboard
    - WritingDesk
    - Lisa sidecar
    - API payload
    - DB persistence
    - board / review artifacts

### Lock / Authority
- `LOCK-001`
  - Product mutation from macB or a runner clone must fail closed.
- `LOCK-002`
  - Final outputs written only to a temporary worktree must fail seal.
- `LOCK-003`
  - `ENGINE_AUTHORITY_SENTINEL` and `NARRATIVE_AUTHORITY_SENTINEL` must both pass for engine or narrative mutation.

### Release / Cutover
- `RC-001`
  - Even if all product and content tests pass, board must remain `NO_GO` while stability window fails.

## Expected Artifacts
- `mission_*_v4` artifacts for worldbook, character, outline, route, story, review
- `openclaw_prompt_governance_review_packet_v2.json`
- `ui_human_packet_v5.json`
- `fullchain_validation_board_v2.json`

## Blocking Invariants
- No product mutation outside macA canonical repo / allowed macA worktrees
- No seal without durable final outputs
- No canonical promotion from Engine Lab without governed verdict chain
