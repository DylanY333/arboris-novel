# W3 Prompt Template SSOT v1 (L2B Canonical)

## Prompt Header Schema (fixed order)
1) Task ID
2) Plane WID
3) Project
4) Router Route
5) State
6) Labels

## target_file (MANDATORY)
The prompt MUST specify exactly one target file path.

Example:
- target_file: docs/auto_code_demo/README.md

## scope_lock
allowed_paths:
- docs/

forbidden_paths:
- backend/
- frontend/
- scripts/
- tools/
- artifacts/
- ~/.config/plane/token
- ~/mswea_runner_surface/**
- /tmp/**

## gates (G0–G3)
- G0: bash scripts/dev/wave2_gates.sh g0
- G1: bash scripts/dev/wave2_gates.sh g1
- G2: bash scripts/dev/wave2_gates.sh g2
- G3: bash scripts/dev/wave2_gates.sh g3

## evidence_requirements
- patch_path
- changed_files
- gate_results

## STOP rules
Any prompt missing target_file or any G0–G3 gate declaration is INVALID and MUST be blocked before Codex execution.
