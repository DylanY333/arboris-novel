# macA Autoflow Ops v1

## Single Entrypoint
- /Users/dylanyeh/mswea_runner_surface/plane_tools/auto_exec_entrypoint_v1.sh

## Pipeline
- claim -> execute -> verify -> evidence -> seal

## Required markers
- MACA_HOST=
- MACA_WORKDIR=
- MACA_CMD=

## Evidence triplet
- _proof.md
- _run.json
- _command.log

## Fail-closed
- stop on gate/preflight/verify/evidence failure
