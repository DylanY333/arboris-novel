# Runner Retry Dispatch v1

This module provides a retry-only sidecar dispatch to the MSWEA bridge.
It never changes the runner exit code and is disabled by default.

## Behavior

- **Kill-switch**: `NS_RUNNER_ENABLED` controls whether the bridge runs.
- **Sidecar only**: bridge failures never affect the runner exit code.
- **Uninstall**: removing `scripts/agent_bridge/**` fully disables integration.

## Usage

```sh
NS_RUNNER_ENABLED=1 \
TASK_ID=NS-RETRY-TEST \
GUARD_COMMAND="echo BRIDGE_ON_SMOKE" \
ALLOWED_PREFIXES="scripts" \
RETRY_BUDGET=1 \
./scripts/runner/runner_retry_dispatch_v1.sh
```

When disabled:

```sh
NS_RUNNER_ENABLED=0 ./scripts/runner/runner_retry_dispatch_v1.sh
```
