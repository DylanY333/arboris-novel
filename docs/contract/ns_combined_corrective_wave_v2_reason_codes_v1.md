# NS Combined Corrective Wave v2 Reason Codes

## Required Codes
- `NG-CORR-001`
  - meta leak not cleared
- `NG-CORR-002`
  - skeleton repetition unresolved
- `NG-CORR-003`
  - route beat not realized
- `NG-CORR-004`
  - contract normalization incomplete
- `NG-CORR-005`
  - narrative UX cross-surface mismatch
- `NG-HOSTLOCK-001`
  - host boundary or authority sentinel failure
- `NG-DURABLE-001`
  - durable retention failure

## Emission Rules
- `QA-NS-CONTRACT-RECERT-001` may emit:
  - `NG-CORR-004`
  - `NG-CORR-005`
  - `NG-HOSTLOCK-001`
  - `NG-DURABLE-001`
- `QA-NS-CORRECTIVE-PILOT-001` may emit:
  - `NG-CORR-001`
  - `NG-CORR-002`
  - `NG-CORR-003`
  - `NG-CORR-005`
  - `NG-HOSTLOCK-001`
  - `NG-DURABLE-001`

## Consumer Rule
- board packets must consume reason codes only
- freeform prose may explain a reason code, but never replace it
