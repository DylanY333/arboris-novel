# plane-import (MAC_A → MAC_B inbox)

Deliver taskmap JSON to the MAC_B Plane import daemon using the existing
delivery script. No Plane token required on MAC_A.

## Usage

```bash
# Path input
bash skills/plane-import/entry.sh /path/to/taskmap.json

# Stdin input
cat /path/to/taskmap.json | bash skills/plane-import/entry.sh -

# Dryrun (validate only, no delivery)
PLANE_IMPORT_DRYRUN=1 bash skills/plane-import/entry.sh /path/to/taskmap.json

# Clipboard input (macOS)
bash skills/plane-import/entry.sh --paste
```

## Flow

MAC_A → deliver_taskmap_to_macb_v1.sh → MAC_B inbox → MAC_B daemon → Plane import
