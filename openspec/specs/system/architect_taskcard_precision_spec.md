# Architect TaskCard Precision Spec v1  
Novel System · Governance / Architect TaskCard Standard

This governance spec makes Architect TaskCards unambiguous by forcing canonical slot paths, evidence sources, and forbidden path lists into C/D sections before Builder starts.

---

# 1. Problem Statement

### Requirement: TaskCard-Precision-Problem
Architect TaskCards MUST address the root causes of STOP/reject cycles: missing canonical slot paths, unclear carriers/keys, absent evidence sources, or reviewers having to guess scope files.

#### Scenario: Stops-Are-Prevented
- GIVEN prior Builder runs were blocked by unclear C/D fields
- WHEN the Architect includes canonical slot paths, evidence file paths, and forbidden alternatives up front
- THEN Builder and Reviewer share a single interpretation and STOP requests caused by ambiguity are avoided.

---

# 2. Mandatory TaskCard C/D Fields

### Requirement: Canonical-Slot-And-Evidence-Mandatory
Every TaskCard C/D section MUST include:
- Canonical slot path(s) verbatim (e.g., `payload_v3.orchestrator_context.warnings[]` — example; must be verified per-task)
- Evidence source: exact spec/schema file path + section heading; line reference policy: cite 1–2 line excerpts or ranges by line numbers when available
- Forbidden paths list: explicitly banned alternatives or legacy names
- Existing carrier only rule: prove the carrier+slot already exists in the cited source; if not provable, Builder MUST STOP and Architect MUST update the spec
- Scope file list: explicit repo-relative paths Builder may touch; no implicit paths allowed

#### Scenario: Builder-Proceeds-With-Canonical-Data
- GIVEN a TaskCard that lists `canonical slot path`, evidence file path with heading, and forbidden paths
- WHEN Builder reviews C/D sections
- THEN Builder can proceed without STOP because slot, carrier, and evidence are single-sourced and unambiguous.

---

### Requirement: Missing-Evidence-Forces-Stop
If a TaskCard cannot prove the carrier/slot with an evidence source, Builder MUST stop and request an Architect spec update before editing any files.

#### Scenario: Missing-Evidence-Triggers-Stop
- GIVEN a TaskCard where the slot path is stated but no evidence file/heading is cited
- WHEN Builder reaches C/D review
- THEN Builder MUST STOP, flag the missing evidence, and request Architect to supply the source before any implementation starts.

---

### Requirement: Forbidden-Paths-Enforced
TaskCards MUST declare forbidden path(s) to block invented or legacy carriers/keys; Builder MUST NOT introduce alternatives outside the allowed canonical list.

#### Scenario: Forbidden-Path-Guardrail
- GIVEN a TaskCard that bans `orchestrator_context.warning_messages` in favor of `orchestrator_context.warnings[]`
- WHEN Builder prepares changes
- THEN Builder MUST refuse any new or modified code/schema using the forbidden path and keep only the canonical slot path.

---

### Requirement: Scope-And-Checklist-Clarity
TaskCards MUST list allowed scope files and include a “Builder cannot misinterpret” acceptance checklist that PM/Reviewer can validate before handoff.

#### Scenario: Reviewer-Uses-Checklist
- GIVEN a TaskCard with explicit scope file list and the acceptance checklist completed
- WHEN Reviewer audits the card pre-handoff
- THEN the checklist confirms canonical slot path, evidence path, forbidden paths, and scope files are all present, so Builder receives a card that cannot be misinterpreted.

---

# 3. Standard TaskCard Example (Spec-only)

Use this format as a copy-ready template; replace placeholders with per-task canonicals and label any illustrative paths as examples to be re-verified.

**A) Goal**  
- Implement warning display consistency for payload_v3 orchestrator warnings (example; must be verified per-task).

**B) Context**  
- Related spec: `openspec/specs/rag/orchestrator_v3_spec.md` (example heading: "Warnings Surface") — verify line numbers before use.  
- No schema changes allowed unless explicitly added to C/D with evidence.

**C) Plan / Scope**  
- Canonical slot path(s): `payload_v3.orchestrator_context.warnings[]` (example; must be verified per-task).  
- Evidence source: `openspec/specs/rag/orchestrator_v3_spec.md` § "Warnings Surface" lines 120–138 (example line range).  
- Forbidden paths: `payload_v3.orchestrator_context.warning_messages`, `orchestrator_context.warns` (examples).  
- Existing carrier only rule: Do not add new carriers; prove `orchestrator_context.warnings[]` exists in evidence. If not provable, STOP and request Architect update.  
- Scope files (repo-relative): `frontend/src/components/WarningsPanel.tsx`, `frontend/src/types/payload_v3.ts` (examples; replace with real targets).  
- Reviewer submission pack expectation: Task Summary + diff covering only listed scope files + checklist confirmation.

**D) Steps**  
1) Read evidence lines and confirm slot path exists.  
2) Inspect scope files for usage; map to canonical slot path.  
3) Remove/avoid forbidden paths; align to canonical slot.  
4) Prepare diff restricted to scope file list.  
5) Fill acceptance checklist and STOP if any item fails.

**E) Definition of Done**  
- Checklist satisfied; no forbidden paths introduced; evidence cited with path + heading + line reference; scope files unchanged outside listed paths; Builder notes “Builder cannot misinterpret” confirmed.

**Builder cannot misinterpret acceptance checklist (complete before handoff):**
- [ ] Canonical slot path(s) present and match evidence heading  
- [ ] Evidence file path + heading + line refs cited  
- [ ] Forbidden paths enumerated and incompatible names banned  
- [ ] Existing carrier proof recorded; STOP if missing  
- [ ] Scope file list explicit and repo-relative  
- [ ] Reviewer submission pack expectation stated
