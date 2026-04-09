# Novel System Runtime Docker Truth v1

## Defaults
- default services: `app, db`
- default db provider: `mysql`
- prompt root contract: `/app/prompts`
- hotcore root contract: `/app/knowledge_hot_core`
- reference-only prompt roots: `/app/prompts/220个`
- reference_only_not_loaded: `True`
- image prompt inventory status: `requires_runtime_parity_check`

## Why This Exists
- Docker truth is runtime truth, not deployment garnish.
- The app image and compose defaults must agree on DB provider, prompt roots, and hotcore availability.

## Mounted Repo Paths
- `../backend/app:/app/app`
- `../backend/prompts:/app/prompts:ro`
- `../knowledge_hot_core:/app/knowledge_hot_core:ro`
- `../frontend/dist:/usr/share/nginx/html`
- `/Users/dylanyeh/models:/models:ro`

## External Dependencies
- `mysql:8.0`
- `OpenAI-compatible model provider`
- `/Users/dylanyeh/models`

