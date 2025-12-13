# Character Center UI Fixes Specification v1

## 1. Purpose and Scope
- Define UI-only fixes for Character Center that surface CharacterProfile v2 + CITAF Analyzer v2 outputs without touching StoryEngine pipelines (NS-WF-003).
- Clarify presentation layers: list → detail → CITAF drill-down → patch feedback, ensuring users can see persona, tags/CE signals, roles/arcs, and patch provenance in one place.
- Align Character Center fields with Worldbook Entity v2 (ids, tags, ce_signals, relations) and Character Patch Flow v2 (NS-CHAR-003/007) so UI state mirrors canonical data.

## 2. Field Surfaces and Layout Levels
- **List Pane (browse):** shows `display_name`/`name`, `id`, `project_id`/`novel_id`, `tags[]`, recency badges (`updated_at`), and role chips derived from `story_signals` (`is_protagonist`, `is_antagonist`, `is_love_interest`).
- **Detail Pane (profile):** editable blocks for identity_core, psychology, voice, biography/brief, occupation/background, tags, story_signals (roles/importance/pov_weight/screen_time_level), and arc hints pulled from CITAF summary.growth_arc_hint.
- **CITAF Pane (analysis v2):** structured display of contradictions/instincts/triggers/aspirations/fears with per-item `strength`, `tags`, `examples`; summary cards for `core_conflict`, `fatal_flaw`, `growth_arc_hint`, `theme_links`.
- **Context & Worldbook alignment strip:** read-only chips showing mapped worldbook fields: `worldbook_id` (same as character id), `ce_signals` excerpt, `tags[]` mirrored to worldbook template-friendly labels, and relation badges (`member-of`, `located-in`, `alliance/hostile-to`).

## 3. Patch Flow Feedback (NS-CHAR-003/007)
- Character Center MUST consume Character Patch Flow v2 results: show `patch_version`, `source_refs`, `updated_at` on the profile header; mark fields touched by the latest patch (identity_core/psychology/voice/citaf/tags).
- Patch apply UX: display diff preview (before/after) and the `patch_summary` sections; show status pill (applied/failed/pending) and last apply result message from NS-CHAR-007 glue.
- Patch conflicts: if a newer patch exists than the loaded profile, block edits with a toast and prompt to refresh profile; if apply fails, surface error with `source_refs` hint.

## 4. Worldbook Entity v2 Consistency
- Character Center surfaces MUST map to Worldbook Entity v2 fields: `display_name` ↔ name, `tags[]` ↔ Template Layer tags, `ce_signals{}` excerpt (stakes/hooks/conflict anchors), `relations[]` (role/faction/location/item links).
- CE signals are read-only in this UI; edits happen in Worldbook Editor, but Character Center shows the latest `ce_signals` to keep authors aware of canon.
- Relation badges use Worldbook relation_type vocabulary (e.g., `member-of`, `hostile-to`, `located-in`) and mirror bidirectionality when applicable.

## ADDED Requirements

### Requirement: Character-Center-Field-Layers
Character Center MUST present four coherent layers—List, Detail, CITAF, and Context/Worldbook strip—so users can browse, edit persona, inspect CITAF v2 signals, and view worldbook alignment without switching modules.

#### Scenario: Switching from list to detail with worldbook strip
- **WHEN** a user selects a character from the list pane
- **THEN** the detail pane SHALL load editable persona blocks, the CITAF pane becomes available, and the context strip SHALL display tags, ce_signals excerpt, and relation badges aligned with Worldbook Entity v2 for that character id

### Requirement: CITAF-v2-Surfacing
Character Center MUST render CITAF v2 outputs with dimension tabs/sections (contradictions, instincts, triggers, aspirations, fears) plus summary cards, preserving item-level fields (`label`, `description`, `examples`, `strength`, `tags`) and growth_arc_hint/core_conflict/fatal_flaw/theme_links.

#### Scenario: Viewing CITAF summary and items
- **WHEN** a CITAF analysis has been run for the active character
- **THEN** the CITAF pane SHALL show summary cards (core_conflict/fatal_flaw/growth_arc_hint/theme_links) and list each dimension’s items with strength/tags/examples, allowing collapse/expand without losing data fidelity

### Requirement: Patch-Flow-Feedback-and-Guardrails
Character Center MUST reflect Character Patch Flow v2 status: show `patch_version`, `source_refs`, and `updated_at`; highlight fields changed by the latest patch; block edits when a newer patch exists until refresh; and surface apply status (applied/failed/pending) with diff preview.

#### Scenario: New patch arrives while editing
- **WHEN** the system detects a higher `patch_version` than the loaded profile while the user is editing
- **THEN** the UI SHALL show a toast explaining a newer patch exists, disable saves until refresh, and present the patch diff (before/after) with source_refs so the user can accept or re-run apply

### Requirement: Worldbook-Alignment-Display
Character Center MUST mirror Worldbook Entity v2 fields on the context strip: tags (template prefixes), ce_signals snippet (hooks/stakes/conflicts), relation badges using relation_type vocabulary, and confirmation that the character id matches the worldbook_id to avoid divergence.

#### Scenario: Displaying faction/location relations
- **WHEN** a character has worldbook relations `member-of` a faction and `located-in` a city
- **THEN** the context strip SHALL show badges for both relations with target display_names, ensure bidirectional edges are reflected when symmetric, and present ce_signals/tags consistent with Worldbook v2

### Requirement: Role-and-Arc-Visibility
Character Center MUST surface story roles and arc hints: show role chips from `story_signals` (protagonist/antagonist/love_interest), importance/pov_weight/screen_time levels, and align arc hints with CITAF summary.growth_arc_hint plus any CE signal stakes to keep arcs visible to authors.

#### Scenario: Checking arc hints alongside roles
- **WHEN** an author views a protagonist with a growth_arc_hint in CITAF summary
- **THEN** the detail pane SHALL display protagonist/importance chips and the arc hint text adjacent to ce_signals/stakes, so the author can verify arc alignment without leaving Character Center

## Builder Task Summary
- Define UI layer responsibilities (List, Detail, CITAF, Context/Worldbook strip) and the fields each layer must show.
- Specify CITAF v2 rendering rules (dimensions + summary cards) and how role/arc hints and CE signals appear together.
- Describe Character Patch Flow v2 feedback behaviors (patch_version, diffs, guardrails) and Worldbook Entity v2 alignment (tags/ce_signals/relations) surfacing in Character Center.
