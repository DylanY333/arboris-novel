#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
AUDIT_ROOT = Path('/Users/dylanyeh/plane_import/audit/v3')
MISSION_ROOT = ROOT / 'artifacts/e2e_longform_mission_v5'
FULL_UI_PACKET = ROOT / 'artifacts/qa/full_ui_allbuttons_v1/ui_human_packet_v5.json'
LISA_UI_PACKET = ROOT / 'artifacts/qa/openclaw_lisa_allbuttons_v1/ui_human_packet_v5.json'
PROMPT_GOV = ROOT / 'artifacts/qa/openclaw_prompt_governance_v2/openclaw_prompt_governance_review_packet_v2.json'
ZERO_TOKEN = ROOT / 'artifacts/qa/zero_token_adapter_v1/zero_token_adapter_contract_v1.json'
STABILITY = AUDIT_ROOT / 'stability_window_report_v1.json'
BOARD_JSON = AUDIT_ROOT / 'fullchain_validation_board_v3.json'
BOARD_MD = AUDIT_ROOT / 'fullchain_validation_board_v3.md'
PACKET_JSON = AUDIT_ROOT / 'chatgpt_review_packet_v1.json'
PACKET_MD = AUDIT_ROOT / 'chatgpt_review_packet_v1.md'
SYSTEM_FUNCTION_TREE = """```mermaid
graph TD
  M1["M1 Ingest"] --> M2["M2 Template"]
  M2 --> M3["M3 Orchestrator/RAG"]
  M3 --> M4["M4 StoryEngine"]
  M4 --> M5["M5 Evaluator"]
  M6["M6 PromptEngine"] --> M4
  M7["M7 Character"] --> M4
  M8["M8 Worldbook"] --> M4
  M9["M9 Debug/Trace"] --> M10["M10 Runtime Validation"]
  M10 --> M11["M11 Governance"]
  M12["M12 WritingDesk / Dashboard"] --> M4
  M12 --> M6
  M12 --> M8
  M13["M13 Engine Registry"] --> M4
  M13 --> M6
  M14["M14 Engine Lab"] --> M13
  M14 --> M16A["M16A Engine Regression"]
  M14 --> M16B["M16B Narrative QA"]
  M15["M15 Voice Registry"] --> M7
  M15 --> M4
  M17["M17 Narrative Safety"] --> M6
  M17 --> M11
```"""
LONGFORM_FLOW = """```mermaid
flowchart LR
  M12["M12 主控制台起手"] --> M1["M1 種子 / 奇聞 / 材料 intake"]
  M1 --> M13["M13 選定 engine pack"]
  M13 --> M14["M14 跑 V0-V4 實驗"]
  M14 --> M6["M6 prompt / overlay proposal"]
  M6 --> M8["M8 世界書融合"]
  M6 --> M7["M7 角色卡 / 聲紋"]
  M8 --> M3["M3 route sandbox / orchestration"]
  M7 --> M3
  M3 --> M4["M4 四層大綱 -> 章義務 -> 場義務 -> draft"]
  M4 --> M5["M5 structural / scene / line repair"]
  M5 --> M16A["M16A engine regression"]
  M5 --> M16B["M16B narrative QA"]
  M16A --> M10["M10 UI/API/DB/Narrative UX truth"]
  M16B --> M10
  M10 --> M11["M11 durable output / seal / host lock"]
  M17["M17 safety / license guard"] -.guard.-> M6
  M17 -.guard.-> M4
  M17 -.guard.-> M5
```"""


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding='utf-8'))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _status(ok: bool, detail: str) -> dict[str, Any]:
    return {'status': 'PASS' if ok else 'FAIL', 'detail': detail}


def build_board(data: dict[str, dict[str, Any]]) -> dict[str, Any]:
    story = data['story']
    review = data['review']
    truth = data['truth']
    full_ui = data['full_ui']
    lisa_ui = data['lisa_ui']
    prompt = data['prompt']
    zero = data['zero']
    stability = data['stability']

    product_ok = full_ui.get('status') == 'PASS'
    content_ok = review.get('final_verdict') == 'PASS' and truth.get('artifact_self_consistency_status') == 'PASS' and truth.get('story_structure_truth_status') == 'PASS'
    openclaw_ok = lisa_ui.get('status') == 'PASS' and zero.get('status') == 'PASS'
    prompt_ok = prompt.get('final_verdict') == 'PASS' and prompt.get('node_coverage_status') == 'PASS'
    release_ok = stability.get('result') == 'PASS' or stability.get('status') == 'PASS'

    overall = 'PASS_WITH_RELEASE_HOLD' if product_ok and content_ok and openclaw_ok and prompt_ok and not release_ok else 'PASS' if product_ok and content_ok and openclaw_ok and prompt_ok and release_ok else 'FAIL'
    return {
        'schema': 'fullchain_validation_board_v3',
        'product_flow_truth': _status(product_ok, 'dashboard/all-buttons/UI packet v5'),
        'content_truth': _status(content_ok, 'mission v5 story/review/truth'),
        'openclaw_truth': _status(openclaw_ok, 'Lisa all-buttons packet + zero-token adapter'),
        'prompt_governance_truth': _status(prompt_ok, 'prompt governance review packet v2'),
        'release_cutover_truth': _status(release_ok, stability.get('reason', 'stability_window')),
        'release_readiness': 'GO' if release_ok else 'NO_GO',
        'overall_status': overall,
    }


def build_packet(board: dict[str, Any], artifact_index: list[dict[str, Any]], data: dict[str, dict[str, Any]]) -> dict[str, Any]:
    story = data['story']
    prompt_manifest = data.get('prompts', {})
    return {
        'schema': 'chatgpt_review_packet_v1',
        'story_title': story.get('title', '赤潮航港失图录'),
        'review_goal': '請 ChatGPT 以內容真相、結構、提示詞治理、Lisa/Zero-Token 與全按鍵真人流五個面向審查 v5 審查包。',
        'system_function_tree_mermaid': SYSTEM_FUNCTION_TREE,
        'longform_flow_mermaid': LONGFORM_FLOW,
        'engine_profile': {
            'engine_id': story.get('engine_id'),
            'engine_version': story.get('engine_version', 'v1'),
            'selected_branch_id': story.get('selected_branch_id'),
            'voice_registry_version': story.get('voice_registry_version', 'v1'),
        },
        'artifact_index': artifact_index,
        'prompt_manifest_summary': {
            'prompt_count': len(prompt_manifest.get('prompts', [])),
            'node_groups': prompt_manifest.get('node_groups', []),
            'provider_adapters': prompt_manifest.get('provider_adapters', []),
        },
        'review_questions': [
            '故事是否真正是節點驅動，而不是模板重寫？',
            '十五章是否功能不同、章尾是否不重複？',
            '世界書、人物、大綱、路線、正文是否一致？',
            '提示詞治理是否可回退、可審核且無污染？',
            'Lisa 是否真的是 sidecar，而不是新的真相源？',
            'Zero-Token fallback 是否會引入真相漂移？',
            '還有哪些補充測試維度與失敗模式應加入？',
        ],
        'review_checklist': {
            '內容真相': ['世界書/角色/大綱/正文/board 一致', '所有自然語言欄位中文'],
            '故事結構': ['chapter_function 全不同', '無章尾模板', '無分析註記入文'],
            '角色聲紋': ['voice registry 可辨識', '決策順序一致'],
            '提示詞治理': ['8 類 family 全覆蓋', 'proposal/diff/verdict/rollback 完整'],
            'Lisa / UI / Narrative UX': ['Lisa 六意圖', 'risk/evidence/rollback 可見', '跨面 ID 一致'],
            '安全 / 授權 / durable retention': ['mimicry guard', 'contamination guard', 'final outputs 落 durable root'],
        },
        'board': board,
    }


def render_board_md(board: dict[str, Any]) -> str:
    lines = ['# Fullchain Validation Board v3', '']
    for key in ['product_flow_truth', 'content_truth', 'openclaw_truth', 'prompt_governance_truth', 'release_cutover_truth']:
        lines.append(f"- {key}: `{board[key]['status']}` / {board[key]['detail']}")
    lines.extend(['', f"- release_readiness: `{board['release_readiness']}`", f"- overall_status: `{board['overall_status']}`"])
    return '\n'.join(lines)


def render_packet_md(packet: dict[str, Any]) -> str:
    lines = [
        '# ChatGPT Review Packet v1',
        '',
        '## A. 任務背景與審查目標',
        packet['review_goal'],
        '',
        '## B. 系統功能樹與長篇流程圖',
        '',
        packet['system_function_tree_mermaid'],
        '',
        packet['longform_flow_mermaid'],
        '',
        '## C. 引擎與聲紋設定',
        f"- engine_id: `{packet['engine_profile']['engine_id']}`",
        f"- engine_version: `{packet['engine_profile']['engine_version']}`",
        f"- selected_branch_id: `{packet['engine_profile']['selected_branch_id']}`",
        f"- voice_registry_version: `{packet['engine_profile']['voice_registry_version']}`",
        '',
        '## D. 世界書 / 人物 / 大綱 / 路線',
        '- 請審查 artifact index 內的 `worldbook`、`character_cards`、`outline`、`detail_outline`、`route_bundle`、`selected_route`。',
        '',
        '## E. 1.5 萬字正文',
        '- 請審查 artifact index 內的 `story_markdown` 與 `story_artifact`。',
        '',
        '## F. 使用到的全鏈提示詞',
        f"- prompt_count: `{packet['prompt_manifest_summary']['prompt_count']}`",
        f"- node_groups: `{', '.join(packet['prompt_manifest_summary']['node_groups'])}`",
        f"- provider_adapters: `{', '.join(packet['prompt_manifest_summary']['provider_adapters'])}`",
        '',
        '## G. Lisa / prompt governance / zero-token adapter 記錄',
        '- 請審查 artifact index 內的 `prompt_governance_review_packet`、`lisa_ui_human_packet_v5`、`zero_token_adapter_contract`。',
        '',
        '## H. UI 全按鍵真人流與 API/DB 證據',
        '- 請審查 artifact index 內的 `ui_human_packet_v5` 與 `lisa_ui_human_packet_v5`，確認 dashboard/all-buttons/Narrative UX 一致。',
        '',
        '## I. Artifact truth / quality / board',
        f"- board_overall_status: `{packet['board']['overall_status']}`",
        f"- release_readiness: `{packet['board']['release_readiness']}`",
        '',
        '## Artifact Index',
    ]
    for item in packet['artifact_index']:
        lines.append(f"- `{item['label']}` -> `{item['path']}` sha256=`{item['sha256']}`")
    lines.extend(['', '## 審查 Checklist'])
    for title, items in packet['review_checklist'].items():
        lines.append(f'- {title}: ' + '；'.join(items))
    lines.extend(['', '## J. 請 ChatGPT 回覆的問題清單'])
    lines.extend([f'- {q}' for q in packet['review_questions']])
    return '\n'.join(lines)


def main() -> int:
    files = {
        'worldbook': MISSION_ROOT / 'fusion/mission_fused_worldbook_v5.json',
        'characters': MISSION_ROOT / 'fusion/mission_character_cards_v5.json',
        'outline': MISSION_ROOT / 'planning/mission_outline_artifact_v5.json',
        'detail_outline': MISSION_ROOT / 'planning/mission_detail_outline_artifact_v5.json',
        'route_bundle': MISSION_ROOT / 'sandbox/mission_plot_forecast_bundle_v5.json',
        'selected_route': MISSION_ROOT / 'sandbox/mission_selected_route_v5.json',
        'story': MISSION_ROOT / 'story/mission_story_artifact_v5.json',
        'story_md': MISSION_ROOT / 'story/short_story_output_v5.md',
        'review': MISSION_ROOT / 'review/mission_publishability_review_v5.json',
        'truth': MISSION_ROOT / 'review/mission_artifact_truth_report_v2.json',
        'prompts': MISSION_ROOT / 'prompts/all_prompts_used_manifest_v1.json',
        'full_ui': FULL_UI_PACKET,
        'lisa_ui': LISA_UI_PACKET,
        'prompt': PROMPT_GOV,
        'zero': ZERO_TOKEN,
        'stability': STABILITY,
    }
    data = {name: _load_json(path) for name, path in files.items() if path.suffix == '.json'}
    board = build_board(data)
    artifact_index = [
        {'label': label, 'path': str(path), 'sha256': _sha256(path)}
        for label, path in [
            ('story_markdown', files['story_md']),
            ('story_artifact', files['story']),
            ('worldbook', files['worldbook']),
            ('character_cards', files['characters']),
            ('outline', files['outline']),
            ('detail_outline', files['detail_outline']),
            ('route_bundle', files['route_bundle']),
            ('selected_route', files['selected_route']),
            ('publishability_review', files['review']),
            ('artifact_truth_report', files['truth']),
            ('all_prompts_used_manifest', files['prompts']),
            ('prompt_governance_review_packet', files['prompt']),
            ('ui_human_packet_v5', files['full_ui']),
            ('lisa_ui_human_packet_v5', files['lisa_ui']),
            ('zero_token_adapter_contract', files['zero']),
        ]
    ]
    packet = build_packet(board, artifact_index, data)

    BOARD_JSON.write_text(json.dumps(board, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    BOARD_MD.write_text(render_board_md(board) + '\n', encoding='utf-8')
    PACKET_JSON.write_text(json.dumps(packet, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    PACKET_MD.write_text(render_packet_md(packet) + '\n', encoding='utf-8')
    print('RESULT=PASS chatgpt_review_packet_v1')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
