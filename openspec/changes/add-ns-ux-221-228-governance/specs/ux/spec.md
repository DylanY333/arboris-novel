# P4 Phase 2 — Advice System Governance (NS-UX-221–228)

## ADDED Requirements

### Requirement: NS-UX-221 Advice Structural Unit
Advice MUST be emitted as a structured unit with explicit identity and fields.

#### Scenario: PASS structured unit
- **WHEN** advice is emitted
- **THEN** it includes advice_id, advice_type, scope_binding, and context_anchor

#### Scenario: FAIL inline advice
- **WHEN** advice text appears inline inside explanation
- **THEN** the output is rejected

### Requirement: NS-UX-222 Advice Fragment Boundary
Advice MUST NOT be fragmented across paragraphs or chapters.

#### Scenario: PASS single-unit advice
- **WHEN** advice is emitted
- **THEN** it is contained in one unit without continuation markers

#### Scenario: FAIL fragmented advice
- **WHEN** advice continues as a second fragment
- **THEN** the output is rejected

### Requirement: NS-UX-223 Advice Reference Model
Advice MUST be explicitly referenceable by advice_id.

#### Scenario: PASS explicit reference
- **WHEN** a response references prior advice
- **THEN** it includes advice_id for the referenced unit

#### Scenario: FAIL implicit reference
- **WHEN** a response says "that advice" without advice_id
- **THEN** the output is rejected

### Requirement: NS-UX-224 Advice Scope Binding
Advice MUST be bound to a declared scope (paragraph, chapter, or character).

#### Scenario: PASS scope bound
- **WHEN** advice is emitted
- **THEN** it declares scope_binding with a valid scope

#### Scenario: FAIL unbound scope
- **WHEN** advice is emitted without scope_binding
- **THEN** the output is rejected

### Requirement: NS-UX-225 Advice Accept/Reject Semantics
Accepting or rejecting advice MUST emit a system event with advice_id.

#### Scenario: PASS explicit decision event
- **WHEN** an author accepts or rejects advice
- **THEN** the system records ACCEPT(advice_id) or REJECT(advice_id)

#### Scenario: FAIL implicit acceptance
- **WHEN** acceptance is implied without a decision event
- **THEN** the output is rejected

### Requirement: NS-UX-226 Advice Application Trace
Advice usage MUST be traceable as applied or not applied.

#### Scenario: PASS application trace
- **WHEN** advice is used
- **THEN** the system records APPLIED(advice_id) or NOT_APPLIED(advice_id)

#### Scenario: FAIL silent application
- **WHEN** advice is applied without a trace event
- **THEN** the output is rejected

### Requirement: NS-UX-227 Advice Drift Detection
Use of advice MUST include drift-check capability by advice_id.

#### Scenario: PASS drift check recorded
- **WHEN** advice is applied
- **THEN** the system records DRIFT_CHECK(advice_id)

#### Scenario: FAIL no drift check
- **WHEN** advice is applied without drift check
- **THEN** the output is rejected

### Requirement: NS-UX-228 Advice Audit and Liability
Advice MUST be auditable with explicit liability attribution.

#### Scenario: PASS audit record
- **WHEN** advice is issued
- **THEN** the system records AUDIT_LOG(advice_id) and LIABILITY=system|author

#### Scenario: FAIL missing liability
- **WHEN** advice is issued without liability attribution
- **THEN** the output is rejected
