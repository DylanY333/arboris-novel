# Module 6 PromptEngine Canonical Paths v1 (SSOT)

This document freezes the canonical input surfaces and processing order for Module 6.
Naming only. No implementation.

## CANONICAL_INPUTS (rg-hittable)
payload_v3
payload_v3.template_context
payload_v3.orchestrator_context
payload_v3.evaluator_context

## CANONICAL_ORDER (rg-hittable)
prompt_context_assemble
prompt_blocks_compose
final_prompt_render
llm_invoke
