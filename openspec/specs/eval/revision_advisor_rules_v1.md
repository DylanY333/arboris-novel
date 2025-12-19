# Revision Advisor Rules SSOT v1

This document freezes the rule-to-suggestion mapping
for Revision Advisor v1.

This SSOT defines naming and text templates only.
No behavior, no computation, no thresholds.

## RULES

hook_low:
  dimension: hook
  suggestion: "Strengthen the opening hook to capture attention earlier."

pacing_low:
  dimension: pacing
  suggestion: "Tighten pacing by reducing redundant or slow-moving sections."

conflict_low:
  dimension: conflict
  suggestion: "Increase tension or stakes to clarify the central conflict."

emotion_low:
  dimension: emotion
  suggestion: "Enhance emotional beats to deepen reader engagement."

clarity_low:
  dimension: clarity
  suggestion: "Clarify scene intent and reduce ambiguous descriptions."

pattern_misalignment:
  dimension: clarity
  suggestion: "Adjust content to better align with the intended template."

Out of scope:
- thresholds
- severity computation
- payload mutation
- evaluator_context modification
