# Novel Engine Registry v1

`NS-ENGINE-002-IMPL-v1` lands the first governed `M13/M14/M15` artifacts for the
vNext builder freeze.

## Purpose

The engine registry promotes novel-generation engines into first-class, versioned
artifacts. An engine pack is not a style tag. It defines:

- reader effects
- activation conditions
- required artifacts
- chapter pressure rules
- scene pressure rules
- hook families
- anti-patterns and forbidden moves
- overlay, eval, and repair references

## Required Engine Fields

Every engine pack must carry:

- `engine_id`
- `engine_name`
- `engine_version`
- `engine_family`
- `compatibility_matrix`
- `promotion_source`
- `target_reader_effects`
- `reader_effect_rubric_ref`
- `activation_conditions`
- `required_artifacts`
- `chapter_pressure_rules`
- `scene_pressure_rules`
- `hook_types`
- `voice_constraints_ref`
- `world_coupling_requirements`
- `obligation_requirements`
- `forbidden_moves`
- `anti_patterns`
- `prompt_overlay_ref`
- `eval_bundle_ref`
- `repair_playbook_ref`

## Seed Engine Families

This first cut freezes four seed families:

1. `ENG-EXPLOSIVE-INVESTIGATION`
2. `ENG-RULES-COGNITIVE-SURVIVAL`
3. `ENG-COMIC-RULE-DISRUPTION`
4. `ENG-EMOTIONAL-STATUS-ASCENT`

## Engine Lab Promotion

`M14` experiment stages are fixed as:

- `V0` baseline trial
- `V1` single-point repair
- `V2` signature amplification
- `V3` world response
- `V4` payoff-cost-combat closure

`promotion_source` must record which `M14` stage promoted a pack into this
registry. This registry only stores canonical packs that have already passed
`M6 -> M5/M16 -> M11` governed writeback.
