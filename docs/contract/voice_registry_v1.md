# Voice Registry v1

`NS-ENGINE-002-IMPL-v1` also freezes the first governed `M15` voice registry.

## Purpose

Voice signatures are distinct from engine packs. Engine packs define how a story
generates pressure. Voice registry entries define how a specific character sounds,
reacts, and refuses to act.

## Required Voice Fields

Every voice profile must include:

- `character_id`
- `voice_signature`
- `lexical_bias`
- `forbidden_phrases`
- `decision_order`
- `conflict_response_order`
- `forbidden_behaviors`
- `forbidden_decision_patterns`

## Canonical Profiles

The first governed freeze ships:

1. `shen_chaosheng_v1`
2. `ruan_wudeng_v1`
3. `gu_huanzhe_v1`

These entries are consumed by engine packs through `voice_constraints_ref`.
