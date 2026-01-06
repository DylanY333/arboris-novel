# P4 Advice Output Envelope SSOT v1 (READ-ONLY)
Status: FROZEN
Applies: Any author-visible output (WritingDesk / Chat / Explain / Voice)

## Intent (MUST)
All author-visible text MUST pass:
1) Language Gate (NS-UX-200)
2) Advice Gates (NS-UX-205–208, 216–220) when in advice mode

## Envelope Schema (MUST)
An output envelope MUST include:
- channel: one of [writingdesk, chat, explain, voice]
- text: string
- is_observation_only: bool (P3 True; P4 advice False)
- advice_mode: bool (False unless explicitly enabled)
- author_confirmed: bool (MUST be True before advice_mode True)
- decision_trace: string (optional; empty allowed)

## Invariants (MUST)
- If advice_mode == True:
  - author_confirmed MUST be True
  - is_observation_only MUST be False
- If advice_mode == False:
  - is_observation_only MUST be True
  - No advice language allowed (NS-UX-200 applies)

## No Guessing (MUST)
If any field is missing, the output MUST be treated as FAIL by guards.
