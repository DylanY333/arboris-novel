# Pytest Addopts Neutralize Policy v1 (SSOT, READ-ONLY)

## Neutralize Rule (MUST)
Any targeted pytest run (non full-suite) MUST neutralize global addopts:
- Use: `pytest -q -o addopts= <target>`
- Targeted runs MUST NOT inherit global coverage gates.

## Scope of Applicability (MUST)
- scripts/ci tests
- scripts/guards targeted pytest
- module-level smoke tests

## Exception Clause (MUST)
- Only tasks explicitly marked as full-suite/coverage MAY use global addopts.

## Prohibitions (MUST NOT)
- Targeted pytest MUST NOT run with global coverage fail-under rules.
