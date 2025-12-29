# MSWEA Bridge v1

## Kill-Switch

The bridge is **OFF by default**. When disabled it will not copy sandboxes,
invoke mini-swe-agent, or run any guard commands.

### Enable

```sh
NS_RUNNER_ENABLED=1 scripts/agent_bridge/mswea_bridge_v1.sh bash -lc 'echo BRIDGE_ON_SMOKE'
```

### Disable (default)

```sh
unset NS_RUNNER_ENABLED
scripts/agent_bridge/mswea_bridge_v1.sh
```

When disabled, the bridge prints:

```
BRIDGE DISABLED (NS_RUNNER_ENABLED=0)
```

and exits 0 without touching the repo.
