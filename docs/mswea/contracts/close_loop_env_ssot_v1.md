# Close-loop Env SSOT v1

This document provides MAC_A-safe defaults for close-loop execution.
It MUST NOT contain any token or secret material.

PLANE_BASE is a MAC_B concern and MUST be sourced on MAC_B; it MUST NOT
be stored in this SSOT.

```json
{
  "defaults": {
    "PLANE_SSH_HOST": "",
    "PLANE_SSH_PORT": "",
    "PLANE_SSH_USER": ""
  },
  "rules": {
    "PLANE_BASE_SOURCE": "MAC_B_ENV"
  }
}
```
