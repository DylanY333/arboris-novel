# Change: add-p6-advice-feedback-v1

## Why
P6 introduces explicit author feedback events for advice, enabling auditability without changing advice generation behavior.

## What Changes
- Add feedback event model (accept/reject/ignore) with timestamp and optional reason.
- Add explicit feedback API that records events only.
- Add feedback audit logger separate from advice generation audit.
- Add author-side single-shot feedback guard.
- Add runtime smoke + observe guard for feedback health.

## Impact
- Affected specs: p6 (new capability)
- Affected code: backend advice feedback services, feedback API, tests, observe guard
