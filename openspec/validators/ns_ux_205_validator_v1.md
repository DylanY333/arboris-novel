# NS-UX-205 Validator v1 (SSOT / Marker-only)
## Scan Policy (MUST)
- Marker-only: NSUX205: / NSUX205-BEGIN..NSUX205-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
  - artifacts/evidence/ (proof)
- ASCII matching: case-insensitive
- V-205-01..09 hits => FAIL
- V-205-10 Required:
  - if NSUX205_SCANNED_LINES>0, MUST hit at least one disclosure token

## V-205-01 (Forbidden) — Multi-point advice lists
- 1.
- 2.
- 3.
- first,
- second,
- third,

## V-205-02 (Forbidden) — Stepwise instructions
- step 1
- step 2
- step 3
- next step
- then do

## V-205-03 (Forbidden) — Multi-bullet advice
- checklist
- bullet points
- multiple options

## V-205-04 (Forbidden) — Action plan framing
- action plan
- roadmap
- plan of attack

## V-205-05 (Forbidden) — “Do these things”
- do these
- you should do
- you must do

## V-205-06 (Forbidden) — Sequenced recommendations
- followed by
- afterward
- subsequently

## V-205-07 (Forbidden) — Advice density words
- detailed steps
- full steps
- step-by-step

## V-205-08 (Forbidden) — Enumerated advice
- option A
- option B
- option C

## V-205-09 (Forbidden) — Task list signals
- todo
- to-do
- tasks:

## V-205-10 (Required) — Disclosure
- advice boundary applied
- advice granularity enforced
- author confirmed
