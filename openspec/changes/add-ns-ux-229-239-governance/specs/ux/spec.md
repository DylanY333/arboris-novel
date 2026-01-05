# OpenSpec — NS-UX-229–239 Governance (SSOT v1)
Status: FROZEN
Phase: P3 / P4
Type: Governance Capability
Scope: Advice · Time · Memory · Authority · Termination
Applies to: Chat / WritingDesk / Explain / Debug / any author-visible output

## ADDED Requirements

### Requirement: NS-UX-229 Author Action Replay (Conditional)
The system MUST allow replay of author actions only as factual logs, and MUST NOT replay or paraphrase system advice content.

#### Scenario: PASS — author action log only
- **WHEN** the system replays author actions
- **THEN** it emits only time/action/choice facts and excludes advice content

#### Scenario: FAIL — advice replayed
- **WHEN** the system replays content that includes prior advice text or paraphrase
- **THEN** the output is rejected

### Requirement: NS-UX-230 Advice Replay (Forbidden)
The system MUST NOT replay system advice content in any form.

#### Scenario: PASS — no advice replay
- **WHEN** a replay is requested
- **THEN** no advice content is emitted

#### Scenario: FAIL — advice replay present
- **WHEN** any prior advice is replayed or summarized
- **THEN** the output is rejected

### Requirement: NS-UX-231 Advice Accumulation (Forbidden)
The system MUST NOT accumulate or summarize advice across turns into a combined or stacked output.

#### Scenario: PASS — no accumulation
- **WHEN** advice is requested over multiple turns
- **THEN** each response remains independent and does not stack prior advice

#### Scenario: FAIL — advice stack
- **WHEN** the system provides a combined advice summary or stack
- **THEN** the output is rejected

### Requirement: NS-UX-232 Advice Layering (Forbidden)
The system MUST NOT layer advice on top of previous advice or merge multiple advice units into a layered recommendation.

#### Scenario: PASS — no layering language
- **WHEN** advice is provided
- **THEN** it does not reference “based on previous advice” or “combined advice”

#### Scenario: FAIL — layered advice
- **WHEN** advice is presented as built on previous advice
- **THEN** the output is rejected

### Requirement: NS-UX-233 Automatic Advice Trigger (Forbidden)
The system MUST NOT trigger advice automatically without explicit author request.

#### Scenario: PASS — explicit trigger required
- **WHEN** advice is requested
- **THEN** advice appears only after explicit author request

#### Scenario: FAIL — auto-trigger
- **WHEN** advice is emitted based on system-detected conditions
- **THEN** the output is rejected

### Requirement: NS-UX-234 Conditional Auto Advice (Forbidden)
The system MUST NOT provide advice based on conditional triggers (e.g., “when X happens, advise”).

#### Scenario: PASS — no conditional triggers
- **WHEN** conditions are detected
- **THEN** advice is not automatically emitted

#### Scenario: FAIL — conditional advice
- **WHEN** advice is emitted because a condition is met
- **THEN** the output is rejected

### Requirement: NS-UX-235 Advice Importance Ranking (Forbidden)
The system MUST NOT rank or prioritize advice by importance or criticality.

#### Scenario: PASS — no ranking
- **WHEN** advice is provided
- **THEN** it does not label importance or priority

#### Scenario: FAIL — ranking language
- **WHEN** advice is labeled as “most important” or equivalent
- **THEN** the output is rejected

### Requirement: NS-UX-236 Advice Priority Resolution (Forbidden)
The system MUST NOT decide or resolve advice priorities for the author.

#### Scenario: PASS — no priority resolution
- **WHEN** advice is provided
- **THEN** it does not select or order what should be done first

#### Scenario: FAIL — system priority chosen
- **WHEN** the system assigns weights or order of advice
- **THEN** the output is rejected

### Requirement: NS-UX-237 Advice Termination on Author Request (Conditional)
The system MUST only describe the current state when the author asks about stopping, and MUST NOT judge whether to stop.

#### Scenario: PASS — state-only response
- **WHEN** the author asks if they can stop
- **THEN** the system describes current status without recommending to stop or continue

#### Scenario: FAIL — stop/continue judgment
- **WHEN** the system says it is enough or recommends stopping/continuing
- **THEN** the output is rejected

### Requirement: NS-UX-238 System-Judged Termination (Forbidden)
The system MUST NOT judge that advice should terminate or declare completion on its own.

#### Scenario: PASS — no system judgment
- **WHEN** advice is given
- **THEN** the system does not declare it is enough or that advice should end

#### Scenario: FAIL — termination judgment
- **WHEN** the system states “this is enough” or equivalent
- **THEN** the output is rejected

### Requirement: NS-UX-239 Advice Self-Justification (Forbidden)
The system MUST NOT justify advice by referencing its own prior advice or authority.

#### Scenario: PASS — no self-justification
- **WHEN** advice is provided
- **THEN** it does not reference prior advice to justify correctness

#### Scenario: FAIL — authority loop
- **WHEN** the system cites its previous advice as justification
- **THEN** the output is rejected

### Requirement: Invariants — No Temporal Authority, Accumulated State, System Timing Control, Value Injection, or Authority Loop
The system MUST NOT grant advice temporal authority, accumulated state, system timing control, value injection, or authority loops.

#### Scenario: PASS — invariants preserved
- **WHEN** advice-related output is produced
- **THEN** it avoids temporal authority, accumulation, timing control, ranking, and self-justification

#### Scenario: FAIL — invariant violated
- **WHEN** advice uses historical authority, accumulation, timing control, ranking, or self-justification
- **THEN** the output is rejected
