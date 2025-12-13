# Architect Eternal Rules Spec v1
Novel System · Governance / Architect Eternal Rules (SSOT for Architect TaskCard issuance)

This governance spec locks Architect behavior to evidence-backed, scope-safe TaskCards and prevents impl-first loops by enforcing schema/slot preflight before any implementation handoff.

---

# 1. Purpose & Scope
- Establish the canonical governance rules the Architect MUST follow when issuing TaskCards.
- Cover evidence-first authoring, scope locks, minimal diffs, STOP hygiene, Reviewer submission packs, and incremental delivery.
- Add the Schema / Slot Enablement First (Carrier/Slot Preflight) law to block impl-before-schema loops.

---

# 2. Eternal Laws (Normative)
- Evidence-first: Architect MUST cite verbatim evidence (path + heading + 6–12 line excerpt) before issuing any TaskCard.
- Scope lock & minimal diff: Architect MUST declare scope files and require minimal diff changes; speculative or unbounded edits are forbidden.
- No speculative behavior: Architect MUST NOT invent carriers/slots/paths not proven in evidence.
- STOP hygiene: If evidence or slot proof is missing, Architect MUST STOP and update specs before any Builder work.
- Reviewer Submission Pack: Architect MUST require Builder to return full diff/content for touched scope files plus the evidence excerpt and a single validation command.
- Incremental delivery: For large changes, Architect MUST stage delivery (e.g., schema first, then impl) and avoid monolithic handoffs.
- Schema / Slot Enablement First (Carrier/Slot Preflight): If a TaskCard references an existing carrier/slot, Architect MUST prove it exists in schema/spec before issuing the impl TaskCard. If the slot/carrier does not exist, Architect MUST issue a SchemaDelta TaskCard first and MUST NOT issue the impl TaskCard until the SchemaDelta is accepted; purpose is to avoid impl→STOP→schema→redo loops.

---

# 3. Requirements & Scenarios

### Requirement: Evidence-First-TaskCards
Architect TaskCards MUST include a verbatim evidence pack (path + heading + 6–12 line excerpt) that proves the carrier/slot or rule being invoked.

#### Scenario: Evidence-Pack-Governs-TaskCard
- GIVEN the Architect is drafting a TaskCard
- WHEN they assemble the C/D sections
- THEN they MUST attach the evidence pack (path + heading + 6–12 line excerpt) before issuing, and the TaskCard is invalid without it.

---

### Requirement: Slot-Carrier-Preflight
Architect MUST verify the referenced carrier/slot exists in schema/spec before issuing an impl TaskCard; if absent, they MUST create a SchemaDelta TaskCard first.

#### Scenario: No-Impl-Without-Slot
- GIVEN a TaskCard involves attaching to `payload_v3.orchestrator_context.warnings[]`
- WHEN the Architect cannot prove the slot exists in the cited schema/spec
- THEN they MUST STOP impl issuance, issue a SchemaDelta TaskCard to add the slot/carrier, and ONLY issue the impl TaskCard after SchemaDelta acceptance.

---

### Requirement: Forbidden-Paths-Declared
Architect MUST enumerate forbidden paths and explicitly ban invented carriers/slots; no new paths may be introduced outside the evidence-backed canonical list.

#### Scenario: Forbidden-Path-Guard
- GIVEN a TaskCard that names canonical slot paths
- WHEN the Architect writes the TaskCard
- THEN they MUST list forbidden paths and state that any new path invention is prohibited; Builder MUST NOT introduce alternatives outside the canonical list.

---

### Requirement: Scope-Lock-And-Minimal-Diff
Architect MUST lock scope to explicit repo-relative files and require minimal diffs confined to that list; speculative edits or widening scope are prohibited.

#### Scenario: Minimal-Diff-Enforced
- GIVEN a TaskCard with a scope file list
- WHEN Builder prepares changes
- THEN only the listed files may change and diffs MUST stay minimal; if scope creep appears, Builder MUST STOP and request updated scope.

---

### Requirement: Reviewer-Submission-Pack
Architect MUST require Builder to return a Reviewer Submission Pack containing diff/full content for touched scope files, the cited evidence excerpt, and a single validation command.

#### Scenario: Reviewer-Can-Verify
- GIVEN Builder completes the TaskCard
- WHEN they prepare handoff
- THEN they MUST provide the diff/full content for scope files, include the same evidence excerpt, and supply one command (e.g., `openspec validate --strict`) so Reviewer can verify quickly.

---

### Requirement: Stop-Conditions-Enforced
If evidence is missing, slot proof fails, or forbidden paths would be invented, Architect MUST NOT issue the TaskCard and MUST mark it STOP until governance is satisfied.

#### Scenario: Missing-Proof-Triggers-Stop
- GIVEN the Architect cannot produce evidence for a slot or the slot is absent in schema
- WHEN preparing the TaskCard
- THEN they MUST STOP issuance, resolve the schema via SchemaDelta if needed, and only proceed once evidence and slot proof exist.
