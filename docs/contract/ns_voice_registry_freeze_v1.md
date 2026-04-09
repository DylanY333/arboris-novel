# SPEC-NS-VOICE-001

## Canonical Voice Schema
- `voice_registry_version`
- `characters`

## Character Fields
- `voice_signature`
- `lexical_bias`
- `forbidden_phrases`
- `decision_order`
- `conflict_response_order`
- `forbidden_behaviors`
- `forbidden_decision_patterns`

## Consumption
- `M4` consumes approved voice registry only
- `M10` must surface `voice_registry_version`
- review surfaces must detect voice drift
