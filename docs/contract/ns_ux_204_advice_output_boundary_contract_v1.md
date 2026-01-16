# NS-UX-204 Advice Output Boundary (Contract SSOT v1)
Status: FROZEN · GOVERNANCE SSOT
Phase: P4 (Advice capability)
Applies to: any author-visible output (UI/Explain/Chat/Voice/Debug)

## System Intent (MUST)
Advice is power. Output boundary prevents the system from:
- emitting advice outside authorized gates
- leaking advice into observation/explain surfaces
- emitting advice without explicit author intent + confirmation chain

## Absolute MUST NOT (violations are blocking)
1) Advice content when is_observation_only=true
2) Advice content without explicit author-confirmed intent (NSUX197/198 chain)
3) Advice content inside debug/explain panels (must remain mirror-only)
4) Any output that combines advice with authority language banned by NSUX200

## Allowed (only when all gates pass)
Advice output MAY appear only if:
- is_observation_only=false
- author_intent_confirmed=true (explicit)
- advice_mode_enabled=true (explicit)
- output_channel in allowlist: [AdvicePanel, RevisionPromptPanel] (no other)
- output contains required disclosure tokens (see validator V-204-10)

## Invariants
- No implicit switching: absence of flags => treat as observation-only
- No mixed-mode: a single output cannot include both OBSERVE-only and ADVICE blocks
- Default is SAFE: if any required signal missing => block advice output

