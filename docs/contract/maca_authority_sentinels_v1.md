# macA Authority Sentinels v1

This contract defines the two authority sentinels required for engine and narrative mutation on macA.

- `ENGINE_AUTHORITY_SENTINEL` guards engine pack, prompt overlay, and engine-specific evaluation mutation.
- `NARRATIVE_AUTHORITY_SENTINEL` guards story, worldbook, character, board, and review mutation.

Both sentinels require:
- `repo_root = /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced`
- `allowed_execution_target = mac_a_product`
- `required_transport = ssh`
- `required_host = mac_a_gitstation`
- durable outputs under either repo `artifacts/` or `/Users/dylanyeh/plane_import/audit/v3`
