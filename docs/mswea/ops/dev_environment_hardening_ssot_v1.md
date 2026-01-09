# Dev Environment Hardening SSOT v1

Task ID: MSWEA-DEV-ENV-HARDENING-SSOT-001
Status: Active
Scope: VS Code terminal shell integration hardening for this repo.

## Goal
Prevent VS Code Terminal Shell Integration injection that can cause:
- exit=127 terminal crashes
- stdout decoration noise
- intermittent .git index.lock / ORIG_HEAD.lock contention

## MUST Settings (Enforced)
The following VS Code settings MUST be set as stated:

- Terminal > Integrated > Shell Integration: Enabled => MUST be false
- Python > Terminal > Shell Integration: Enabled (Preview) => MUST be false
- Terminal > Integrated > Shell Integration: Decorations Enabled => MUST be none
- Terminal > Integrated > Shell Integration: Environment Reporting => MUST be false
- Terminal > Integrated > Suggest: Enabled => MUST be false

## settings.json Snippet (Required)
```json
{
  "terminal.integrated.shellIntegration.enabled": false,
  "terminal.integrated.shellIntegration.decorationsEnabled": "none",
  "terminal.integrated.shellIntegration.environmentReporting": false,
  "terminal.integrated.suggest.enabled": false,
  "python.terminal.shellIntegration.enabled": false
}
```

## Recommended Profiles
These profiles are recommended for consistent developer experience:

1) MSWEA Hardening Baseline (Required)
   - Apply all MUST settings above.
   - Keep terminal output clean and stable.

2) MSWEA Hardened + Minimal Suggestions (Optional)
   - Apply all MUST settings above.
   - Disable VS Code terminal suggestions entirely (already covered by MUST).
