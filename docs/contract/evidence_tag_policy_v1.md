# Evidence Tag Policy SSOT v1
# Purpose:
# - Declare which git tag patterns count as "module tag" evidence.
# - meta-guard MUST treat a module as tag=yes if ANY tag matching the module patterns
#   exists AND resolves to the current main HEAD commit (tag=HEAD rule).
#
# Format (one module per line):
# <ModuleKey>: <glob1>,<glob2>,...
#
# Notes:
# - Globs are git tag --list patterns (shell-style).
# - This file is SSOT; update here, not in guard code.
# - Module tags are existence evidence only; tag=HEAD is enforced only for P0 tags.

Module1-Data: NS-RAG-*,NS-INGEST-*,NS-WB-*,NS-QA-DB-*
Module2-Template: NS-RAG-04*,NS-SYS-906*
Module3-Orchestrator: NS-RAG-920-*,NS-RAG-015*,NS-RAG-016*,NS-RAG-017*,NS-RAG-018*,NS-RAG-019*
Module4-StoryEngine: NS-SE-930-*,NS-SE-*,NS-WF-*,NS-PE-010*
Module5-Evaluator: NS-EVAL-*
Module6-PromptEngine: NS-PE-90*,NS-PE-91*
Module7-Character: NS-CHAR-*,CS-*
Module8-Worldbook: NS-WB-*
Module9-Debug: NS-RAG-01*,NS-SE-00*,NS-EVAL-D*,NS-RAG-020*
Module10-DBQA: NS-QA-DB-*
Module11-MultiChat: NS-SYS-*
Module12-WritingDesk: NS-UX-*,NS-WF-004*
