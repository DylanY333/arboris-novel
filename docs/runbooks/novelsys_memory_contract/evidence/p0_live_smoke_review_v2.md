# P0 Live Smoke Review v2

## Scope
- Dashboard: `http://127.0.0.1:1216/`
- Worldbook: `http://127.0.0.1:1216/worldbook`
- WritingDesk: `http://127.0.0.1:1216/writing-desk`
- PromptLibrary: `http://127.0.0.1:1216/prompt-library`
- Settings: `http://127.0.0.1:1216/settings`

## Result
- Docker rebuild (`bash scripts/dev/run_docker_mysql_stack_v1.sh --build`): PASS
- Dashboard page load: PASS
- Worldbook page load: PASS
- WritingDesk page load: PASS
- PromptLibrary page load: PASS
- Settings page load: PASS
- API `/api/worldbook/entities/1/context`: PASS
- API `/api/llm-config`: PASS
- API `/api/writingdesk/snapshots/index`: PASS
- API `/api/prompt-modules/`: PASS
- Drift check: PASS

## Rebuild truth
- No runtime hotpatch step was used.
- Frontend builder network path switched to `https://registry.npmmirror.com` with fallback `https://registry.npmjs.org`.
- Frontend install gate now verifies required binaries `run-p`, `vite`, `vue-tsc` before allowing build to continue.

## Artifacts
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/p0_docker_rebuild_network_switch_v1.log`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/p0_live_page_checks_after_rebuild_v2.log`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/p0_live_api_checks_after_rebuild_v2.log`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/worldbook_context_live_after_rebuild_v2.json`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/llm_config_live_after_rebuild_v2.json`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/writingdesk_snapshots_live_after_rebuild_v2.json`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/prompt_modules_live_after_rebuild_v2.json`
- `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/runbooks/novelsys_memory_contract/evidence/drift_check_v2_report.json`
