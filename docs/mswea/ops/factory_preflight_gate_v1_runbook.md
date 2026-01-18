# Factory Preflight Gate v1 Runbook

## Purpose
Run a single preflight guard before every TaskCard to normalize guard exec-bit policy, ignore known workspace noise, and classify untracked files deterministically.

## Command (must run before every TaskCard)
```
./scripts/guards/factory_preflight_gate_v1_run_all.sh
```

## Allowlist
- data/snapshots/

## Output Signals
- EVD-0=guard-chmod
- EVD-1=workspace-status-porcelain
- EVD-2=strict-count
- EVD-3=untracked-classify
- EVD-4=final

## Result
- FACTORY_PREFLIGHT_GATE_V1=PASS or FACTORY_PREFLIGHT_GATE_V1=FAIL
- exit=0 or exit=1
