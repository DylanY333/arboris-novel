# P0 Live Smoke Review v1

## Scope
- Dashboard: `http://127.0.0.1:1216/`
- Worldbook: `http://127.0.0.1:1216/worldbook`
- WritingDesk: `http://127.0.0.1:1216/writing-desk`
- PromptLibrary: `http://127.0.0.1:1216/prompt-library`
- Settings: `http://127.0.0.1:1216/settings`

## Result
- Dashboard: PASS
- Worldbook page load: PASS
- Worldbook entity detail load: PASS after runtime refresh
- WritingDesk snapshot missing-state surface: PASS
- Lisa hook management surface render: PASS
- PromptLibrary load + apply-to-ChatAssistant flow: PASS
- Settings / llm-config surface render: PASS

## Live API checks
- `/api/worldbook/entities/1/context` -> 200
- `/api/llm-config` -> 200
- `/api/writingdesk/snapshots/index` -> 200 with `availability=missing`
- `/api/prompt-modules/` -> 200

Artifacts:
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/p0_live_api_checks.log`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/worldbook_context_live.json`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/llm_config_live.json`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/writingdesk_snapshots_live.json`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/prompt_modules_live.json`

## Important caveat
The canonical repo changes were validated against the running Docker app via a runtime hotpatch refresh:
- backend route files copied into running `arboris-app`
- frontend production build created at `/tmp/nsdist` and copied into `/usr/share/nginx/html`
- container restarted and health returned `healthy`

This proves the user-facing behavior for P0, but it is **not yet sealed as rebuild-safe deployment truth**.

## Remaining blocker
`bash scripts/dev/run_docker_mysql_stack_v1.sh --build` still fails in the frontend-builder stage because `node:20-slim` npm (`10.8.2`) aborts during `npm ci` with:
- `npm error Exit handler never called!`
- downstream symptom: missing `run-p`

Artifacts:
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/p0_docker_rebuild.log`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/p0_docker_rebuild_after_fix.log`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/p0_container_hotpatch.log`

## Reviewer verdict
- Product-gap P0 behavior: PASS
- Memory drift contract: PASS (previous drift report still aligned)
- Rebuild-safe deployment path: BLOCKED pending Docker frontend-builder fix
