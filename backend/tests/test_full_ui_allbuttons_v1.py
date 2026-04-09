from __future__ import annotations

from scripts.tools.run_full_ui_allbuttons_v1 import build_packet


INVENTORY = {
    'surfaces': [
        {'surface_id': 'dashboard', 'route_found': True, 'component_found': True, 'control_count': 2, 'controls': [{'control_id': 'dash-1', 'label': '主控制台', 'type': 'button', 'click_handler': 'goDashboard'}]},
        {'surface_id': 'writingdesk', 'route_found': True, 'component_found': True, 'control_count': 1, 'controls': [{'control_id': 'wd-1', 'label': '寫作桌面', 'type': 'button', 'click_handler': 'goWritingDesk'}]},
        {'surface_id': 'lisa', 'route_found': True, 'component_found': True, 'control_count': 1, 'controls': [{'control_id': 'lisa-1', 'label': 'Lisa', 'type': 'button', 'click_handler': 'openLisa'}]},
        {'surface_id': 'admin', 'route_found': True, 'component_found': True, 'control_count': 0, 'controls': []},
        {'surface_id': 'debug', 'route_found': True, 'component_found': True, 'control_count': 0, 'controls': []},
        {'surface_id': 'trace', 'route_found': True, 'component_found': True, 'control_count': 0, 'controls': []},
        {'surface_id': 'diagnostic', 'route_found': True, 'component_found': True, 'control_count': 0, 'controls': []},
        {'surface_id': 'inspiration', 'route_found': True, 'component_found': True, 'control_count': 1, 'controls': []},
        {'surface_id': 'outline', 'route_found': True, 'component_found': True, 'control_count': 1, 'controls': []},
        {'surface_id': 'prompt_studio', 'route_found': True, 'component_found': True, 'control_count': 1, 'controls': []},
        {'surface_id': 'fusion', 'route_found': True, 'component_found': True, 'control_count': 1, 'controls': []},
        {'surface_id': 'longform', 'route_found': True, 'component_found': True, 'control_count': 1, 'controls': []},
    ]
}
BASELINE = {
    'entry_surface': 'dashboard',
    'dashboard_navigation_status': 'PASS',
    'api_assertions': [{'name': 'api-ok'}],
    'db_assertions': [{'name': 'db-ok'}],
    'results': [{'id': 'dashboard', 'status': 'PASS', 'route': '/', 'screenshot': '/tmp/dash.png', 'payload': {'title': '主控制台'}}],
}


def test_build_packet_full_has_v5_shape() -> None:
    packet = build_packet('full', INVENTORY, BASELINE)
    assert packet['schema'] == 'ui_human_packet_v5'
    assert packet['status'] == 'PASS'
    assert packet['entry_surface'] == 'dashboard'
    assert packet['dashboard_navigation_status'] == 'PASS'
    assert packet['button_count'] >= 1
    assert packet['screenshots'] == ['/tmp/dash.png']
    assert packet['dom_payloads'][0]['payload']['title'] == '主控制台'


def test_build_packet_lisa_requires_contracts() -> None:
    packet = build_packet(
        'lisa',
        INVENTORY,
        BASELINE,
        panel_contract={'status': 'PASS'},
        prompt_governance={'final_verdict': 'PASS'},
        zero_token={'status': 'PASS'},
    )
    assert packet['status'] == 'PASS'
    assert packet['panel_contract']['status'] == 'PASS'
    assert packet['prompt_governance']['final_verdict'] == 'PASS'
    assert packet['zero_token_contract']['status'] == 'PASS'
