#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from scripts.tools.generate_full_ui_inventory_v1 import build_report as build_inventory_report
from scripts.tools.generate_full_ui_inventory_v1 import OUT_JSON as INVENTORY_JSON
from scripts.tools.generate_full_ui_inventory_v1 import OUT_MD as INVENTORY_MD

ROOT = Path(__file__).resolve().parents[2]
BASELINE_UI = ROOT / 'artifacts/qa/openclaw_integration_recert_v1/ui_human_packet_v4.json'
PANEL_CONTRACT = ROOT / 'artifacts/qa/openclaw_panel_v3/openclaw_panel_contract_v1.json'
PROMPT_GOV = ROOT / 'artifacts/qa/openclaw_prompt_governance_v2/openclaw_prompt_governance_review_packet_v2.json'
ZERO_TOKEN = ROOT / 'artifacts/qa/zero_token_adapter_v1/zero_token_adapter_contract_v1.json'
OUTPUTS = {
    'full': {
        'dir': ROOT / 'artifacts/qa/full_ui_allbuttons_v1',
        'json': ROOT / 'artifacts/qa/full_ui_allbuttons_v1/ui_human_packet_v5.json',
        'md': ROOT / 'artifacts/qa/full_ui_allbuttons_v1/ui_human_packet_v5.md',
        'surface_ids': ['dashboard', 'inspiration', 'outline', 'prompt_studio', 'fusion', 'writingdesk', 'longform', 'lisa', 'admin', 'debug', 'trace', 'diagnostic'],
    },
    'lisa': {
        'dir': ROOT / 'artifacts/qa/openclaw_lisa_allbuttons_v1',
        'json': ROOT / 'artifacts/qa/openclaw_lisa_allbuttons_v1/ui_human_packet_v5.json',
        'md': ROOT / 'artifacts/qa/openclaw_lisa_allbuttons_v1/ui_human_packet_v5.md',
        'surface_ids': ['dashboard', 'writingdesk', 'lisa', 'admin', 'debug', 'trace', 'diagnostic'],
    },
}


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding='utf-8'))


def _ensure_inventory() -> dict[str, Any]:
    if not INVENTORY_JSON.exists() or not INVENTORY_MD.exists():
        report = build_inventory_report()
        INVENTORY_JSON.parent.mkdir(parents=True, exist_ok=True)
        INVENTORY_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        INVENTORY_MD.write_text('# UI Inventory v1\n', encoding='utf-8')
        return report
    return _load_json(INVENTORY_JSON)


def build_packet(
    scope: str,
    inventory: dict[str, Any],
    baseline: dict[str, Any],
    panel_contract: dict[str, Any] | None = None,
    prompt_governance: dict[str, Any] | None = None,
    zero_token: dict[str, Any] | None = None,
) -> dict[str, Any]:
    scope_conf = OUTPUTS[scope]
    selected_surfaces = [surface for surface in inventory['surfaces'] if surface['surface_id'] in scope_conf['surface_ids']]
    route_ok = all(surface['route_found'] for surface in selected_surfaces)
    component_ok = all(surface['component_found'] for surface in selected_surfaces)
    dashboard_status = baseline.get('dashboard_navigation_status', 'UNKNOWN')
    step_actions = []
    visible_assertions = []
    screenshots = []
    dom_payloads = []

    for surface in selected_surfaces:
        step_actions.append({
            'surface_id': surface['surface_id'],
            'mode': 'inventory',
            'button_count': surface['control_count'],
            'component_found': surface['component_found'],
            'route_found': surface['route_found'],
        })
        visible_assertions.append({
            'surface_id': surface['surface_id'],
            'assertion_type': 'surface_inventory',
            'route_found': surface['route_found'],
            'component_found': surface['component_found'],
            'control_count': surface['control_count'],
        })
        for control in surface.get('controls', []):
            visible_assertions.append({
                'surface_id': surface['surface_id'],
                'assertion_type': 'control_inventory',
                'button_id': control['control_id'],
                'label': control['label'],
                'control_type': control['type'],
                'expected_effect': control.get('click_handler') or control.get('target'),
            })

    for result in baseline.get('results', []):
        step_actions.append({
            'surface_id': result.get('id'),
            'mode': 'baseline_recert',
            'status': result.get('status'),
            'route': result.get('route'),
        })
        if result.get('screenshot'):
            screenshots.append(result['screenshot'])
        if 'payload' in result:
            dom_payloads.append({'id': result.get('id'), 'payload': result.get('payload')})

    packet = {
        'schema': 'ui_human_packet_v5',
        'scope': scope,
        'verification_mode': 'inventory+baseline+contract',
        'entry_surface': baseline.get('entry_surface', 'dashboard'),
        'dashboard_navigation_status': dashboard_status,
        'status': 'PASS',
        'surface_count': len(selected_surfaces),
        'button_count': sum(surface['control_count'] for surface in selected_surfaces),
        'step_actions': step_actions,
        'visible_assertions': visible_assertions,
        'api_assertions': baseline.get('api_assertions', []),
        'db_assertions': baseline.get('db_assertions', []),
        'screenshots': screenshots,
        'dom_payloads': dom_payloads,
        'baseline_results': baseline.get('results', []),
        'inventory_ref': str(INVENTORY_JSON),
    }

    if dashboard_status != 'PASS' or not route_ok or not component_ok:
        packet['status'] = 'FAIL'

    if scope == 'lisa':
        packet['panel_contract'] = panel_contract
        packet['prompt_governance'] = prompt_governance
        packet['zero_token_contract'] = zero_token
        if not panel_contract or panel_contract.get('status') != 'PASS':
            packet['status'] = 'FAIL'
        if not prompt_governance or prompt_governance.get('final_verdict') != 'PASS':
            packet['status'] = 'FAIL'
        if not zero_token or zero_token.get('status') != 'PASS':
            packet['status'] = 'FAIL'
    return packet


def render_markdown(packet: dict[str, Any]) -> str:
    lines = [
        '# UI Human Packet v5',
        '',
        f"- scope: `{packet['scope']}`",
        f"- status: `{packet['status']}`",
        f"- entry_surface: `{packet['entry_surface']}`",
        f"- dashboard_navigation_status: `{packet['dashboard_navigation_status']}`",
        f"- surface_count: `{packet['surface_count']}`",
        f"- button_count: `{packet['button_count']}`",
        '',
        '## Step Actions',
    ]
    for action in packet['step_actions']:
        lines.append(f"- `{action['surface_id']}` / `{action['mode']}`")
    lines.extend(['', '## Visible Assertions'])
    for assertion in packet['visible_assertions'][:40]:
        lines.append(f"- `{assertion['surface_id']}` / `{assertion['assertion_type']}`")
    if packet.get('panel_contract'):
        lines.extend(['', '## Lisa Contracts', f"- panel_status: `{packet['panel_contract']['status']}`", f"- prompt_governance: `{packet['prompt_governance']['final_verdict']}`", f"- zero_token: `{packet['zero_token_contract']['status']}`"])
    return '\n'.join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--scope', choices=sorted(OUTPUTS), default='full')
    args = parser.parse_args()

    inventory = _ensure_inventory()
    baseline = _load_json(BASELINE_UI)
    panel = _load_json(PANEL_CONTRACT) if args.scope == 'lisa' else None
    prompt_gov = _load_json(PROMPT_GOV) if args.scope == 'lisa' else None
    zero_token = _load_json(ZERO_TOKEN) if args.scope == 'lisa' else None
    packet = build_packet(args.scope, inventory, baseline, panel, prompt_gov, zero_token)

    out = OUTPUTS[args.scope]
    out['dir'].mkdir(parents=True, exist_ok=True)
    out['json'].write_text(json.dumps(packet, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    out['md'].write_text(render_markdown(packet) + '\n', encoding='utf-8')
    if packet['status'] != 'PASS':
        print(f"RESULT=FAIL scope={args.scope}")
        return 1
    print(f"RESULT=PASS scope={args.scope} output_json={out['json']} output_md={out['md']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
