# Close-loop Env SSOT v1

This document provides MAC_A-safe defaults for close-loop execution.
It MUST NOT contain any token or secret material.

PLANE_BASE is a MAC_B concern and MUST be sourced on MAC_B; it MUST NOT
be stored in this SSOT. Use PLANE_BASE_MAC_B_ONLY as the MAC_B-only base.

```json
{
  "defaults": {
    "PLANE_SSH_HOST": "100.113.180.76",
    "PLANE_SSH_PORT": "22",
    "PLANE_SSH_USER": "dylanyeh",
    "PLANE_WORKSPACE_SLUG": "novel-system",
    "PLANE_PROJECT": "Factory",
    "PLANE_BASE_MAC_B_ONLY": "http://192.168.64.2:8080",
    "MAC_B_WRAPPER_PATH": "$HOME/mswea_runner_surface/close_loop/mac_b_writeback_wrapper_v1.sh",
    "PLANE_REPO_ROOT": "/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced-runner"
  },
  "rules": {
    "PLANE_BASE_SOURCE": "MAC_B_ENV",
    "PLANE_STATE_UUID_MAP_PATH": "docs/mswea/contracts/plane_state_uuid_map_phase1_v1.md"
  }
}
```
