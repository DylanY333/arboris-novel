#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DOC_PATH = ROOT / 'docs/arch/openclaw_lisa_prompt_v3.md'
PANEL_CONTRACT = ROOT / 'artifacts/qa/openclaw_panel_v3/openclaw_panel_contract_v1.json'
SECURITY_AUDIT = ROOT / 'artifacts/qa/openclaw_integration_recert_v1/openclaw_security_audit_v1.json'
OUT_DIR = ROOT / 'artifacts/qa/zero_token_adapter_v1'
OUT_JSON = OUT_DIR / 'zero_token_adapter_contract_v1.json'
OUT_MD = OUT_DIR / 'zero_token_adapter_contract_v1.md'
PRIORITY_NODES = [
    'seed_intake',
    'engine_distillation',
    'route_sandbox compare',
    'structural_repair',
    'prompt_review',
]
UX_ALIASES = {
    'snapshot_only': {
        'workspace_access': 'read_only',
        'tool_policy': 'deny_mutating_tools',
        'evidence_visibility': 'required',
    },
    'execute_guarded': {
        'workspace_access': 'guarded_mutation',
        'tool_policy': 'allowlist_only',
        'mutation_plan': 'required',
        'rollbackability': 'required',
    },
}
FALLBACK_TARGET = 'system_configured_llm_provider'


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding='utf-8'))


def build_contract() -> dict[str, Any]:
    doc_text = DOC_PATH.read_text(encoding='utf-8')
    panel = _load_json(PANEL_CONTRACT)
    security = _load_json(SECURITY_AUDIT)
    summary = security.get('summary', {})
    critical = int(summary.get('critical', 0))
    warnings = int(summary.get('warn', 0))

    errors: list[str] = []
    if panel.get('status') != 'PASS':
        errors.append('panel_contract_not_pass')
    for needle in ['openclaw-zero-token', 'provider_adapter_id', 'snapshot_only', 'execute_guarded', 'fallback_receipt']:
        if needle not in doc_text:
            errors.append(f'doc_missing:{needle}')

    security_status = 'PASS' if critical == 0 and warnings == 0 else 'PASS_WITH_WARNINGS' if critical == 0 else 'FAIL'
    schema_status = 'PASS' if not [e for e in errors if not e.startswith('panel_contract_not_pass')] else 'FAIL'

    contract = {
        'schema': 'zero_token_adapter_contract_v1',
        'status': 'PASS' if panel.get('status') == 'PASS' and schema_status == 'PASS' and critical == 0 else 'FAIL',
        'provider_adapter_id': 'openclaw-zero-token',
        'integration_mode': 'provider_adapter',
        'primary_provider_status': 'UNCONFIGURED',
        'priority_nodes': PRIORITY_NODES,
        'auth_state': 'UNCONFIGURED',
        'auth_freshness': 'UNKNOWN',
        'browser_session_health': 'UNKNOWN',
        'schema_compliance_status': schema_status,
        'security_audit_status': security_status,
        'security_summary': summary,
        'ux_aliases': UX_ALIASES,
        'fallback_receipt': {
            'status': 'READY',
            'target_provider': FALLBACK_TARGET,
            'trigger_conditions': [
                'auth_missing_or_expired',
                'browser_session_unhealthy',
                'provider_timeout',
                'schema_non_compliant',
                'security_audit_not_green',
            ],
            'note': 'Fallback keeps the same governed schema/eval/seal path and must not create a new truth layer.',
        },
        'errors': errors,
    }
    return contract


def render_markdown(contract: dict[str, Any]) -> str:
    lines = [
        '# Zero-Token Adapter Contract v1',
        '',
        f"- status: `{contract['status']}`",
        f"- provider_adapter_id: `{contract['provider_adapter_id']}`",
        f"- integration_mode: `{contract['integration_mode']}`",
        f"- primary_provider_status: `{contract['primary_provider_status']}`",
        f"- auth_state: `{contract['auth_state']}`",
        f"- auth_freshness: `{contract['auth_freshness']}`",
        f"- browser_session_health: `{contract['browser_session_health']}`",
        f"- schema_compliance_status: `{contract['schema_compliance_status']}`",
        f"- security_audit_status: `{contract['security_audit_status']}`",
        '',
        '## Priority Nodes',
    ]
    lines.extend([f'- `{node}`' for node in contract['priority_nodes']])
    lines.extend([
        '',
        '## Fallback Receipt',
        f"- status: `{contract['fallback_receipt']['status']}`",
        f"- target_provider: `{contract['fallback_receipt']['target_provider']}`",
    ])
    lines.extend([f"- trigger: `{item}`" for item in contract['fallback_receipt']['trigger_conditions']])
    lines.extend([
        '',
        '## UX Aliases',
        f"- snapshot_only: `{json.dumps(contract['ux_aliases']['snapshot_only'], ensure_ascii=False)}`",
        f"- execute_guarded: `{json.dumps(contract['ux_aliases']['execute_guarded'], ensure_ascii=False)}`",
        '',
        '## Errors',
    ])
    lines.extend([f'- `{item}`' for item in contract['errors']] or ['- none'])
    return '\n'.join(lines)


def main() -> int:
    contract = build_contract()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(contract, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    OUT_MD.write_text(render_markdown(contract) + '\n', encoding='utf-8')
    if contract['status'] != 'PASS':
        print('RESULT=FAIL zero_token_adapter_contract_v1')
        return 1
    print('RESULT=PASS zero_token_adapter_contract_v1')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
