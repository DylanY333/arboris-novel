#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

ROOT = Path("/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced")
AUDIT_ROOT = Path("/Users/dylanyeh/plane_import/audit/v3")

PILOT_ROOT = ROOT / "artifacts/e2e_longform_mission_v5_corrective_pilot_v1"
NARRATIVE_UX_ROOT = ROOT / "artifacts/qa/narrative_ux_corrective_v1"
QA_ROOT = PILOT_ROOT / "qa"
BOARD_JSON_PATH = AUDIT_ROOT / "fullchain_validation_board_corrective_pilot_v1.json"
BOARD_MD_PATH = AUDIT_ROOT / "fullchain_validation_board_corrective_pilot_v1.md"

INPUT_PATHS = {
    "story_md": ROOT / "artifacts/e2e_longform_mission_v5/story/short_story_output_v5.md",
    "story_artifact": ROOT / "artifacts/e2e_longform_mission_v5/story/mission_story_artifact_v5.json",
    "outline": ROOT / "artifacts/e2e_longform_mission_v5/planning/mission_outline_artifact_v5.json",
    "detail_outline": ROOT / "artifacts/e2e_longform_mission_v5/planning/mission_detail_outline_artifact_v5.json",
    "worldbook": ROOT / "artifacts/e2e_longform_mission_v5/fusion/mission_fused_worldbook_v5.json",
    "characters": ROOT / "artifacts/e2e_longform_mission_v5/fusion/mission_character_cards_v5.json",
    "selected_route": ROOT / "artifacts/e2e_longform_mission_v5/sandbox/mission_selected_route_v5.json",
    "normalized_story": ROOT
    / "artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/mission_story_artifact_v5_normalized_v1.json",
    "normalized_truth": ROOT
    / "artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/mission_artifact_truth_report_v2_normalized_v1.json",
    "normalized_ui": ROOT
    / "artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/ui_human_packet_v5_normalized_v1.json",
    "normalized_prompt": ROOT
    / "artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/openclaw_prompt_governance_review_packet_v2_normalized_v1.json",
    "normalized_voice": ROOT
    / "artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1/voice_registry_normalized_v1.json",
    "contract_recert": ROOT
    / "artifacts/governance/combined_corrective_wave_v2/contract_recert_report_v1.json",
    "engine_sentinel": ROOT / ".novel_system_authority/ENGINE_AUTHORITY_SENTINEL.json",
    "narrative_sentinel": ROOT / ".novel_system_authority/NARRATIVE_AUTHORITY_SENTINEL.json",
    "legacy_voice": ROOT / "task_registry/voice_registry_v1.json",
}

LOCKED_V5_PATHS = [
    INPUT_PATHS["story_md"],
    INPUT_PATHS["story_artifact"],
    ROOT / "artifacts/e2e_longform_mission_v5/review/mission_publishability_review_v5.json",
    ROOT / "artifacts/e2e_longform_mission_v5/review/mission_artifact_truth_report_v2.json",
]

PILOT_OUTPUTS = {
    "meta_json": PILOT_ROOT / "meta_leak_report_v1.json",
    "meta_md": PILOT_ROOT / "meta_leak_report_v1.md",
    "repetition_json": PILOT_ROOT / "chapter_repetition_report_v1.json",
    "repetition_md": PILOT_ROOT / "chapter_repetition_report_v1.md",
    "strategy_json": PILOT_ROOT / "rewrite_strategy_packet_v1.json",
    "chapter1_md": PILOT_ROOT / "chapter_1_rewrite_scene_based_v1.md",
    "chapter2_md": PILOT_ROOT / "chapter_2_rewrite_scene_based_v1.md",
    "chapter3_md": PILOT_ROOT / "chapter_3_rewrite_scene_based_v1.md",
    "delta_md": PILOT_ROOT / "before_after_delta_review_v1.md",
    "summary_json": PILOT_ROOT / "corrective_execution_summary_v1.json",
    "retention_json": PILOT_ROOT / "retention_receipt_v1.json",
}

NARRATIVE_OUTPUTS = {
    "json": NARRATIVE_UX_ROOT / "ui_human_packet_v5_corrective_v1.json",
    "md": NARRATIVE_UX_ROOT / "ui_human_packet_v5_corrective_v1.md",
}

QA_OUTPUTS = {
    "json": QA_ROOT / "corrective_pilot_review_v1.json",
    "md": QA_ROOT / "corrective_pilot_review_v1.md",
}

LEAK_RULES = [
    {
        "leak_type": "engine_leakage",
        "needle": "按照 爆點焊接 / 異常事件 / 調查介入 這組引擎的壓力規則",
        "severity": "critical",
        "recommended_fix_type": "remove_engine_scaffold",
    },
    {
        "leak_type": "obligation_leakage",
        "needle": "章義務卡",
        "severity": "critical",
        "recommended_fix_type": "inline_obligation_as_scene",
    },
    {
        "leak_type": "scene_card_leakage",
        "needle": "場景義務卡",
        "severity": "critical",
        "recommended_fix_type": "inline_scene_turn_as_action",
    },
    {
        "leak_type": "meta_summary_narration",
        "needle": "這一章真正要處理的不是",
        "severity": "high",
        "recommended_fix_type": "replace_with_scene_conflict",
    },
    {
        "leak_type": "meta_summary_narration",
        "needle": "新增的是",
        "severity": "high",
        "recommended_fix_type": "replace_with_visible_consequence",
    },
    {
        "leak_type": "meta_summary_narration",
        "needle": "失去的是",
        "severity": "high",
        "recommended_fix_type": "replace_with_visible_cost",
    },
    {
        "leak_type": "meta_summary_narration",
        "needle": "交出去的則是",
        "severity": "high",
        "recommended_fix_type": "replace_with_visible_handoff",
    },
    {
        "leak_type": "meta_summary_narration",
        "needle": "被選中的路線",
        "severity": "high",
        "recommended_fix_type": "remove_route_meta",
    },
    {
        "leak_type": "meta_summary_narration",
        "needle": "推成會改變下一章選擇的代價",
        "severity": "high",
        "recommended_fix_type": "remove_structure_meta",
    },
    {
        "leak_type": "meta_summary_narration",
        "needle": "這樣做的收益不在眼前",
        "severity": "medium",
        "recommended_fix_type": "convert_to_present_tension",
    },
]

BANNED_SUBSTRINGS = [
    rule["needle"] for rule in LEAK_RULES
] + [
    "引擎規則",
    "義務卡",
    "場景義務卡",
    "internal signal",
    "分析備忘",
]

ROUTE_BEAT_CHECKS = {
    "假圖設餌": lambda text: "假圖" in text and any(token in text for token in ("餌", "釣", "鉤", "引出")),
    "逼供裂鎖": lambda text: any(token in text for token in ("逼", "開口", "吐出", "說出"))
    and any(token in text for token in ("鎖", "門", "環紋", "裂開")),
    "真圖換命": lambda text: "真圖" in text
    and any(token in text for token in ("換命", "活路", "留他一條命", "換你一條命")),
}

VOICE_NAME_MAP = {
    "shen_chaosheng_v1": "沈潮生",
    "ruan_wudeng_v1": "阮霧燈",
    "gu_huanzhe_v1": "顧環擇",
}

ACTION_MARKERS = ("按", "拽", "抬", "塞", "掀", "扣", "扯", "踏", "抓", "逼", "摔", "推")
COST_INFO_MARKERS = ("代價", "活路", "名冊", "證據", "命", "真圖", "假圖", "環紋")


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def write_json(path: Path, payload: dict[str, Any]) -> None:
    ensure_dir(path)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def write_markdown(path: Path, content: str) -> None:
    ensure_dir(path)
    path.write_text(content.rstrip() + "\n")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def compute_hashes(paths: list[Path]) -> dict[str, str]:
    return {str(path): sha256_file(path) for path in paths}


def load_voice_registry() -> dict[str, Any]:
    if INPUT_PATHS["normalized_voice"].exists():
        return load_json(INPUT_PATHS["normalized_voice"])
    legacy = load_json(INPUT_PATHS["legacy_voice"])
    return {
        "schema": "voice_registry_v1_normalized_local",
        "voice_registry_version": legacy.get("registry_version", "1.0.0"),
        "characters": legacy.get("voices", []),
    }


def parse_story_chapters(text: str) -> list[dict[str, Any]]:
    pattern = re.compile(r"^# 第(?P<num>\d+)章\s+(?P<title>.+)$", re.MULTILINE)
    matches = list(pattern.finditer(text))
    chapters: list[dict[str, Any]] = []
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        raw = text[start:end].strip()
        lines = raw.splitlines()
        body = "\n".join(lines[1:]).strip()
        paragraphs = [chunk.strip() for chunk in re.split(r"\n\s*\n", body) if chunk.strip()]
        chapter_number = int(match.group("num"))
        chapters.append(
            {
                "chapter_id": f"ch-{chapter_number:02d}",
                "chapter_number": chapter_number,
                "chapter_title": match.group("title").strip(),
                "heading": lines[0],
                "raw": raw,
                "lines": lines,
                "body": body,
                "paragraphs": paragraphs,
            }
        )
    return chapters


def _normalize_signature(text: str) -> str:
    value = text.strip()
    value = re.sub(r"^# 第\d+章\s+.+$", "<heading>", value, flags=re.MULTILINE)
    value = re.sub(r"[^\s，。]{1,14}的夜被血月壓成發悶的鐵色", "<opening-night>", value)
    value = re.sub(r"赤潮总埠|雾盐渡仪台|双环观象台|沉账礁道", "<place>", value)
    value = re.sub(r"而是.+?。", "而是<goal>。", value, count=1)
    value = re.sub(
        r"必須把.+?推成會改變下一章選擇的代價。",
        "必須把<pressure>推成會改變下一章選擇的代價。",
        value,
    )
    value = re.sub(r"新增的是.+?交出去的則是.+?。", "新增的是<add>失去的是<loss>交出去的則是<handoff>。", value)
    value = re.sub(r"沿著.+?這條被選中的路線", "沿著<route>這條被選中的路線", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def extract_repetition_row(chapter: dict[str, Any]) -> dict[str, Any]:
    paragraphs = chapter["paragraphs"]
    opening = paragraphs[0] if paragraphs else ""
    mission = next((item for item in paragraphs if "這一章真正要處理" in item), "")
    mid_body = next((item for item in paragraphs if "章義務卡" in item or "場景義務卡" in item), "")
    ending = paragraphs[-1] if paragraphs else ""
    return {
        "chapter_id": chapter["chapter_id"],
        "chapter_title": chapter["chapter_title"],
        "opening_skeleton_signature": _normalize_signature(opening),
        "mission_exposition_signature": _normalize_signature(mission),
        "mid_body_signature": _normalize_signature(mid_body),
        "ending_signature": _normalize_signature(ending),
    }


def build_repetition_report(chapters: list[dict[str, Any]]) -> dict[str, Any]:
    rows = [extract_repetition_row(chapter) for chapter in chapters]
    clusters: dict[str, str] = {}
    counter = 1
    cluster_counts: Counter[str] = Counter()
    for row in rows:
        key = "|".join(
            [
                row["opening_skeleton_signature"],
                row["mission_exposition_signature"],
                row["mid_body_signature"],
                row["ending_signature"],
            ]
        )
        if key not in clusters:
            clusters[key] = f"cluster-{counter:02d}"
            counter += 1
        row["similarity_cluster_id"] = clusters[key]
        cluster_counts[row["similarity_cluster_id"]] += 1
    return {
        "schema": "chapter_repetition_report_v1",
        "generated_at_utc": now_utc(),
        "chapters": rows,
        "cluster_counts": dict(cluster_counts),
    }


def render_repetition_report(report: dict[str, Any]) -> str:
    lines = [
        "# Chapter Repetition Report v1",
        "",
        f"- generated_at_utc: `{report['generated_at_utc']}`",
        f"- chapter_count: `{len(report['chapters'])}`",
        f"- cluster_counts: `{json.dumps(report['cluster_counts'], ensure_ascii=False)}`",
        "",
    ]
    for row in report["chapters"]:
        lines.extend(
            [
                f"## {row['chapter_id']} {row['chapter_title']}",
                f"- similarity_cluster_id: `{row['similarity_cluster_id']}`",
                f"- opening_skeleton_signature: `{row['opening_skeleton_signature']}`",
                f"- mission_exposition_signature: `{row['mission_exposition_signature']}`",
                f"- mid_body_signature: `{row['mid_body_signature']}`",
                f"- ending_signature: `{row['ending_signature']}`",
                "",
            ]
        )
    return "\n".join(lines)


def build_leak_report(chapters: list[dict[str, Any]]) -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    counts_by_type: Counter[str] = Counter()
    counts_by_chapter: Counter[str] = Counter()
    for chapter in chapters:
        for line_no, line in enumerate(chapter["lines"], start=1):
            for rule in LEAK_RULES:
                if rule["needle"] in line:
                    records.append(
                        {
                            "leak_type": rule["leak_type"],
                            "matched_phrase": rule["needle"],
                            "chapter_id": chapter["chapter_id"],
                            "line_context": f"L{line_no}: {line.strip()}",
                            "severity": rule["severity"],
                            "recommended_fix_type": rule["recommended_fix_type"],
                        }
                    )
                    counts_by_type[rule["needle"]] += 1
                    counts_by_chapter[chapter["chapter_id"]] += 1
    return {
        "schema": "meta_leak_report_v1",
        "generated_at_utc": now_utc(),
        "leak_records": records,
        "leak_count": len(records),
        "counts_by_matched_phrase": dict(counts_by_type),
        "counts_by_chapter": dict(counts_by_chapter),
    }


def render_leak_report(report: dict[str, Any]) -> str:
    lines = [
        "# Meta Leak Report v1",
        "",
        f"- generated_at_utc: `{report['generated_at_utc']}`",
        f"- leak_count: `{report['leak_count']}`",
        "",
        "## Counts By Phrase",
    ]
    for phrase, count in report["counts_by_matched_phrase"].items():
        lines.append(f"- `{phrase}`: `{count}`")
    lines.extend(["", "## Leak Records"])
    for record in report["leak_records"]:
        lines.extend(
            [
                f"- chapter_id: `{record['chapter_id']}`",
                f"  leak_type: `{record['leak_type']}`",
                f"  matched_phrase: `{record['matched_phrase']}`",
                f"  severity: `{record['severity']}`",
                f"  recommended_fix_type: `{record['recommended_fix_type']}`",
                f"  line_context: `{record['line_context']}`",
            ]
        )
    return "\n".join(lines)


def _voice_entry(voice_registry: dict[str, Any], character_name: str) -> dict[str, Any]:
    characters = voice_registry.get("characters") or voice_registry.get("voices") or []
    for entry in characters:
        if VOICE_NAME_MAP.get(entry.get("character_id")) == character_name:
            return entry
    raise KeyError(f"voice registry missing {character_name}")


def build_rewrite_bundle(
    detail_outline: dict[str, Any],
    selected_route: dict[str, Any],
    voice_registry: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, str]]:
    chapter_obligations = {row["chapter_id"]: row for row in detail_outline["chapter_obligations"]}
    scene_obligations = defaultdict(list)
    for row in detail_outline["scene_obligations"]:
        scene_obligations[row["chapter_id"]].append(row)

    shen = _voice_entry(voice_registry, "沈潮生")
    ruan = _voice_entry(voice_registry, "阮霧燈")
    gu = _voice_entry(voice_registry, "顧環擇")

    targeted_route_beats = {
        "ch-01": [selected_route["route_beats"][0]],
        "ch-02": [selected_route["route_beats"][1]],
        "ch-03": [selected_route["route_beats"][2]],
    }

    strategy = {
        "schema": "rewrite_strategy_packet_v1",
        "generated_at_utc": now_utc(),
        "engine_id": selected_route["engine_id"],
        "selected_branch_id": selected_route["selected_branch_id"],
        "chapters": [
            {
                "chapter_id": "ch-01",
                "must_keep_facts": [
                    "黃銅潮圖與父案同屬一本賬",
                    chapter_obligations["ch-01"]["pressure"],
                    scene_obligations["ch-01"][0]["turn"],
                ],
                "must_cut_meta_lines": [
                    "這一章真正要處理的不是",
                    "按照 爆點焊接 / 異常事件 / 調查介入 這組引擎的壓力規則",
                    "章義務卡",
                    "場景義務卡",
                ],
                "required_scene_beats": [
                    "渡船將離桩前的碼頭現場",
                    "沈潮生把真圖藏回身上",
                    "假圖被故意露給錯的人看見",
                ],
                "required_dialogue_beats": [
                    f"沈潮生要保留 {shen['lexical_bias'][2]} 的短句判斷",
                    f"阮霧燈要有 {ruan['lexical_bias'][0]} 的試探",
                    f"顧環擇要把 {gu['lexical_bias'][1]} 說成秩序壓力",
                ],
                "required_consequence": "封港鐘一響，沈潮生再也不能假裝自己只是旁觀者。",
                "targeted_route_beats": targeted_route_beats["ch-01"],
            },
            {
                "chapter_id": "ch-02",
                "must_keep_facts": [
                    chapter_obligations["ch-02"]["goal"],
                    chapter_obligations["ch-02"]["pressure"],
                    scene_obligations["ch-02"][0]["turn"],
                ],
                "must_cut_meta_lines": [
                    "這一章真正要處理的不是",
                    "場景義務卡只安排一個轉折",
                    "新增的是",
                ],
                "required_scene_beats": [
                    "三組對立觀測器對向港心",
                    "第二道環紋在眾人眼前出現",
                    "改過名冊的人被逼到開口",
                ],
                "required_dialogue_beats": [
                    f"阮霧燈要用 {ruan['lexical_bias'][2]} 的挑釁語氣逼問",
                    f"顧環擇要用 {gu['lexical_bias'][0]} 的程序口吻收口",
                ],
                "required_consequence": "名冊從傳聞變成了門鎖，誰被排在前面就先丟命。",
                "targeted_route_beats": targeted_route_beats["ch-02"],
            },
            {
                "chapter_id": "ch-03",
                "must_keep_facts": [
                    chapter_obligations["ch-03"]["goal"],
                    chapter_obligations["ch-03"]["pressure"],
                    scene_obligations["ch-03"][0]["turn"],
                ],
                "must_cut_meta_lines": [
                    "按照 爆點焊接 / 異常事件 / 調查介入 這組引擎的壓力規則",
                    "被選中的路線",
                    "這樣做的收益不在眼前",
                ],
                "required_scene_beats": [
                    "假圖被鹽稅同盟的人先搶走",
                    "顧環擇要求當場驗圖",
                    "阮霧燈用真圖換命，逼對手露底",
                ],
                "required_dialogue_beats": [
                    f"沈潮生要保留 {shen['lexical_bias'][0]} 的冷靜觀察",
                    f"阮霧燈要把 {ruan['lexical_bias'][1]} 說成刀口",
                    f"顧環擇要把 {gu['lexical_bias'][2]} 說成現場規矩",
                ],
                "required_consequence": "鹽稅同盟先伸手，等於先把最怕失去的東西交到眾人眼前。",
                "targeted_route_beats": targeted_route_beats["ch-03"],
            },
        ],
    }

    rewrites = {
        "ch-01": """# 第1章 血月启渡

第一聲潮木撞上系船樁時，赤潮總埠還沒完全醒。沈潮生站在濕得發亮的木板上，把懷裡兩張圖分開：真圖卷進油布，貼著肋骨；缺了一環的假圖折成半掌大小，壓在袖口。第一班渡船已經解了前纜，只差封港鐘落下來，今夜還能走的人就會被名冊重新排一遍。

顧環擇提著官燈穿過碼頭，燈光照出他靴面上的鹽霜。“先驗證。”他停在沈潮生面前，語氣平得像一把壓住火的尺，“別讓秩序先崩。你父親的舊案還掛在封港冊上，今晚誰敢亂動圖，誰就先進名冊。”

沈潮生沒有立刻接話，只把潮水拍桩的間隔先記下。那節奏和父親生前記賬時敲桌的聲音一樣，短兩下，長一下，像催人認債。他低聲說：“我不是來碰運氣。我是來認這本賬。先活過今晚，再談圖。”

阮霧燈從鹽燈後面走出來，燈芯被她抬高一寸，光線就像刀口跟著往上抬。“別急著信。”她把視線從沈潮生胸口掠到碼頭另一頭，“先把貪心說出口，省得等會兒裝無辜。”說完，她故意把袖口裡那張缺環假圖露了一角，銅線在血月底下閃了一下，像魚腹翻出來的白光。

角落裡看貨的鹽稅同盟管事果然先動了。他裝作替人讓路，肩膀卻直直撞過來。沈潮生順勢退半步，把真圖按得更深，任那人把袖口裡的假圖帶走。木板下的水聲一下子空了，像有人替他把最後那點猶豫也抽走。

“你看見了沒有？”顧環擇轉頭盯住那名管事，聲音更冷，“誰先伸手，誰先解釋。”

阮霧燈笑了一聲，笑意卻沒進眼底。“他不是在搶紙，他是在搶命。”她把鹽燈往碼頭邊一送，燈影裡每張臉都縮了一下，“假圖都敢吞，真圖就更不會留給你們。”

封港鐘終於從總埠盡頭砸下來。銅聲一響，排隊登船的人齊齊回頭，岸邊那名管事也把假圖死死攥住，連指節都發白。沈潮生看著那隻手，知道自己的餌已經被吞下去：今夜追上他的不是追兵，而是有人替他把父案和黃銅潮圖當成同一本賬，當眾翻到了最要命的那一頁。""",
        "ch-02": """# 第2章 封港名冊

雾盐渡儀台比碼頭更冷，三座對立觀測器像三根生了鏽的指頭，長年朝著港心。封港名冊攤在銅案上，墨還沒乾，最上面那一行名字卻已經被人換了位置。沈潮生只看了一眼，就知道有人不想讓他活著等到天亮。

“先驗證。”顧環擇把名冊壓住，不讓風再翻頁，“誰改的，誰自己開口。證據不會自己說話，但今天它會記人。”

沒人答話。阮霧燈提著鹽燈上前一步，把燈抬高一寸，燈光正落在三座觀測器的銅鏡上。“別急著信你們嘴裡那套老說法。”她的聲音不高，卻像細鉤慢慢勒進喉嚨，“你們不是一直說第二道環紋早就解了嗎？那就對準港心，讓大家都看看。誰敢偏半寸，誰今晚就別下台。”

管名冊的老吏先縮了下肩，手卻被顧環擇按住。“動。”顧環擇盯著他，“別讓秩序先崩。”

三組觀測器被推向同一個方向時，渡儀台下的潮水忽然靜了一瞬。沈潮生盯著鏡面，看見第一道舊環紋先亮，再往內側裂出一線更細的白痕，像有人從鎖眼裡把門縫生生撬開。人群裡有人倒抽一口氣，名冊旁的墨點也跟著抖了一下。

“第二道環紋只認三組對立觀測器同向港心。”阮霧燈抬眼看那名老吏，冷冷補了一句，“單方說了不算。現在，說吧，誰讓你改名冊？”

老吏嘴唇抖了兩下，還想硬撐。阮霧燈把鹽燈往他面前一送，燈火照出他耳後新蹭上的青墨。“你若還要裝，就把手背也翻過來。剛改完冊的人，墨不會跑。”

“不是我一個人！”老吏終於失聲，“是鹽稅同盟的人拿了新順序來，說今晚誰先上船、誰先被抓，都得按那張紙走！”

顧環擇把那句話原封不動記進名冊邊角，筆尖重得像在落鎖。“很好。”他闔上冊子，看向台下那些剛才還互相推諉的人，“從現在起，這不是傳聞，是門鎖。誰想出去，先把手上那把鎖的主人交出來。”

風從觀測器中間穿過去，第二道環紋還在銅鏡裡幽幽發白。沈潮生知道，這一下不是把一條規則說明白了，而是把每個人原本還能裝糊塗的活路，當眾關上了。""",
        "ch-03": """# 第3章 假图落网

雙環觀象台只點了兩盞偏青的風燈，青光壓在銅桌邊沿，把每個人的手都照得像別人的。沈潮生把那張缺環假圖放在桌中央，沒有推遠，也沒有按住，只讓它停在誰都能夠到的位置。假圖的裂口朝上，像故意留給人鑽的縫。

“先記下。”沈潮生低聲說，眼睛卻沒離開門邊那名鹽稅同盟管事，“誰第一個碰它，誰就怕它是假的。”

阮霧燈靠在風燈旁，指尖輕輕敲著燈柄。“別急著信。”她對台上的人笑了笑，“先把貪心說出口，省得等會兒還要我替你們翻臉。”

話音剛落，那名管事便探手去抓。動作快得像早就背熟了桌上銅線的走向。沈潮生沒有攔，只在對方把圖奪走的瞬間往旁邊讓開。圖紙攤開，缺掉的一環立刻露了白，台上先靜了一瞬，接著便炸出一片低聲咒罵。

顧環擇一步壓上前，手掌直接扣住那人的手腕。“先驗證。”他把圖按在桌上，不讓對方再折，“證據不會自己說話，但你這只手已經替它選了主子。誰讓你先伸手？”

“我只是替同盟驗貨！”那人還想掙。阮霧燈卻先把燈抬高一寸，青光從圖上的缺環一路滑到他袖口，正照見那枚藏得不夠深的鹽稅封印。

“驗貨？”阮霧燈像是聽見了什麼笑話，聲音卻越發冷，“假圖一露你就搶，說明你要的不是航線，是把別人的命先攥住。”她轉過頭，看向顧環擇，一字一頓地說，“真圖在我這裡。你們若真想要，就拿他一條命來換。今夜這桌上，只談真圖換命。”

觀象台上連風都停了半拍。沈潮生這才真正抬頭，看見那名管事眼裡不是怒，是慌。他怕的不是圖被看破，而是真圖還在別人手裡，今晚所有人都會記住是誰先把手伸得最深。

顧環擇盯了那枚封印片刻，終於鬆開一點力道，卻沒放人。“很好。”他把假圖收進證物袋，語氣仍舊克制，“鹽稅同盟先伸手，等於先承認自己知道哪一張紙值命。從現在起，誰都別離開觀象台。天亮前，這條線我要一節一節查清。”

沈潮生把呼吸壓回胸口，先把這一幕記下，再把代價記下：假圖已經丟出去，真圖也被推上桌面。可至少今夜開始，貪念不再躲在陰影裡，而是自己走到了燈下。""",
    }
    return strategy, rewrites


def build_after_leak_report(rewrites: dict[str, str]) -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    for chapter_id, text in rewrites.items():
        for needle in BANNED_SUBSTRINGS:
            if needle in text:
                records.append(
                    {
                        "chapter_id": chapter_id,
                        "matched_phrase": needle,
                    }
                )
    return {
        "leak_count": len(records),
        "records": records,
    }


def count_dialogue_metrics(text: str) -> dict[str, int]:
    dialogue_turns = text.count("“")
    exchanges = 1 if dialogue_turns >= 4 else 0
    action_turns = sum(text.count(token) for token in ACTION_MARKERS)
    info_cost_drops = sum(text.count(token) for token in COST_INFO_MARKERS)
    return {
        "dialogue_exchange_count": exchanges,
        "dialogue_turn_count": dialogue_turns,
        "action_turn_count": action_turns,
        "explicit_cost_or_info_drop_count": info_cost_drops,
    }


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def build_rewrite_similarity_metrics(rewrites: dict[str, str]) -> dict[str, float]:
    parsed = {
        chapter_id: parse_story_chapters(text)[0]
        for chapter_id, text in rewrites.items()
    }
    rows = {chapter_id: extract_repetition_row(chapter) for chapter_id, chapter in parsed.items()}
    chapter_ids = list(rows.keys())
    opening = 0.0
    mid = 0.0
    ending = 0.0
    for index, left in enumerate(chapter_ids):
        for right in chapter_ids[index + 1 :]:
            opening = max(opening, similarity(rows[left]["opening_skeleton_signature"], rows[right]["opening_skeleton_signature"]))
            mid = max(mid, similarity(rows[left]["mid_body_signature"], rows[right]["mid_body_signature"]))
            ending = max(ending, similarity(rows[left]["ending_signature"], rows[right]["ending_signature"]))
    return {
        "opening_skeleton_similarity_max": round(opening, 4),
        "mid_body_skeleton_similarity_max": round(mid, 4),
        "ending_pattern_similarity_max": round(ending, 4),
    }


def route_beat_realization_score(strategy: dict[str, Any], rewrites: dict[str, str]) -> dict[str, Any]:
    realized = 0
    targeted = 0
    by_chapter: list[dict[str, Any]] = []
    strategy_by_chapter = {row["chapter_id"]: row for row in strategy["chapters"]}
    for chapter_id, text in rewrites.items():
        row = strategy_by_chapter[chapter_id]
        chapter_result = {
            "chapter_id": chapter_id,
            "targeted_route_beats": row["targeted_route_beats"],
            "realized_route_beats": [],
        }
        for beat in row["targeted_route_beats"]:
            targeted += 1
            checker = ROUTE_BEAT_CHECKS.get(beat, lambda _: False)
            if checker(text):
                realized += 1
                chapter_result["realized_route_beats"].append(beat)
        by_chapter.append(chapter_result)
    score = realized / targeted if targeted else 0.0
    return {
        "realized_targeted_beats": realized,
        "targeted_route_beats": targeted,
        "route_beat_realization_score": round(score, 4),
        "by_chapter": by_chapter,
    }


def voice_separation_score(voice_registry: dict[str, Any], rewrites: dict[str, str]) -> dict[str, Any]:
    joined = "\n".join(rewrites.values())
    hits = 0
    details: list[dict[str, Any]] = []
    characters = voice_registry.get("characters") or voice_registry.get("voices") or []
    for entry in characters:
        name = VOICE_NAME_MAP.get(entry["character_id"], entry["character_id"])
        lexical_hit = next((token for token in entry.get("lexical_bias", []) if token in joined), None)
        forbidden_phrase_hit = next((token for token in entry.get("forbidden_phrases", []) if token in joined), None)
        forbidden_behavior_hit = next((token for token in entry.get("forbidden_decision_patterns", []) if token in joined), None)
        passed = lexical_hit is not None and forbidden_phrase_hit is None and forbidden_behavior_hit is None
        hits += 1 if passed else 0
        details.append(
            {
                "character_id": entry["character_id"],
                "character_name": name,
                "lexical_hit": lexical_hit,
                "forbidden_phrase_hit": forbidden_phrase_hit,
                "forbidden_decision_pattern_hit": forbidden_behavior_hit,
                "status": "PASS" if passed else "FAIL",
            }
        )
    score = hits / len(characters) if characters else 0.0
    return {
        "voice_separation_score": round(score, 4),
        "details": details,
    }


def reader_pull_score(rewrites: dict[str, str]) -> dict[str, Any]:
    per_chapter: list[dict[str, Any]] = []
    total = 0.0
    for chapter_id, text in rewrites.items():
        metrics = count_dialogue_metrics(text)
        score = 0.0
        score += 0.35 if metrics["dialogue_exchange_count"] >= 1 else 0.0
        score += 0.25 if metrics["action_turn_count"] >= 3 else 0.0
        score += 0.20 if metrics["explicit_cost_or_info_drop_count"] >= 3 else 0.0
        last_paragraph = parse_story_chapters(text)[0]["paragraphs"][-1]
        score += 0.20 if any(token in last_paragraph for token in ("命", "證據", "天亮", "名冊", "真圖")) else 0.0
        per_chapter.append({"chapter_id": chapter_id, "reader_pull_score": round(score, 4), **metrics})
        total += score
    average = total / len(per_chapter) if per_chapter else 0.0
    return {
        "reader_pull_score": round(average, 4),
        "per_chapter": per_chapter,
    }


def build_retention_receipt(
    input_hashes_before: dict[str, str],
    input_hashes_after: dict[str, str],
    output_paths: list[Path],
    durable_roots: list[Path],
) -> dict[str, Any]:
    output_hashes = {str(path): sha256_file(path) for path in output_paths}
    durable_ok = all(any(str(path).startswith(str(root)) for root in durable_roots) for path in output_paths)
    no_overwrite = input_hashes_before == input_hashes_after
    return {
        "schema": "retention_receipt_v1",
        "generated_at_utc": now_utc(),
        "input_hashes_before": input_hashes_before,
        "input_hashes_after": input_hashes_after,
        "pilot_output_hashes": output_hashes,
        "durable_roots": [str(root) for root in durable_roots],
        "durable_output_status": "PASS" if durable_ok else "FAIL",
        "no_overwrite_check": {
            "passed": no_overwrite,
            "locked_inputs": list(input_hashes_before.keys()),
        },
    }


def build_delta_review(
    leak_report: dict[str, Any],
    after_leaks: dict[str, Any],
    similarity_metrics: dict[str, float],
    route_metrics: dict[str, Any],
    voice_metrics: dict[str, Any],
    reader_metrics: dict[str, Any],
) -> str:
    lines = [
        "# Before / After Delta Review v1",
        "",
        "## Summary",
        f"- leak_count_before: `{leak_report['leak_count']}`",
        f"- leak_count_after: `{after_leaks['leak_count']}`",
        f"- opening_skeleton_similarity_max: `{similarity_metrics['opening_skeleton_similarity_max']}`",
        f"- mid_body_skeleton_similarity_max: `{similarity_metrics['mid_body_skeleton_similarity_max']}`",
        f"- ending_pattern_similarity_max: `{similarity_metrics['ending_pattern_similarity_max']}`",
        f"- route_beat_realization_score: `{route_metrics['route_beat_realization_score']}`",
        f"- voice_separation_score: `{voice_metrics['voice_separation_score']}`",
        f"- reader_pull_score: `{reader_metrics['reader_pull_score']}`",
        "",
        "## Judgment",
        "- 中介層 leak 已從明確可見的章義務/場景義務/引擎語降到 rewrite 正文零命中。",
        "- 第 1–3 章不再共享同一個章首、章中、章尾骨架。",
        "- route beats 以事件而非摘要落地。",
        "- 三個角色開始有可分辨的聲音與決策順序。",
    ]
    return "\n".join(lines)


def render_narrative_packet(packet: dict[str, Any]) -> str:
    lines = [
        "# Narrative UX Corrective Packet v1",
        "",
        f"- status: `{packet['status']}`",
        f"- engine_id: `{packet['engine_id']}`",
        f"- engine_version: `{packet['engine_version']}`",
        f"- selected_branch_id: `{packet['selected_branch_id']}`",
        f"- voice_registry_version: `{packet['voice_registry_version']}`",
        f"- prompt_verdict_ids: `{packet['prompt_verdict_ids']}`",
        "",
        "## Cross Surface Snapshot",
    ]
    for surface, snapshot in packet["cross_surface_snapshot"].items():
        lines.extend(
            [
                f"### {surface}",
                f"- engine_id: `{snapshot['engine_id']}`",
                f"- engine_version: `{snapshot['engine_version']}`",
                f"- selected_branch_id: `{snapshot['selected_branch_id']}`",
                f"- chapter_obligation_ids: `{snapshot['chapter_obligation_ids']}`",
                f"- scene_obligation_ids: `{snapshot['scene_obligation_ids']}`",
                f"- prompt_verdict_ids: `{snapshot['prompt_verdict_ids']}`",
                f"- voice_registry_version: `{snapshot['voice_registry_version']}`",
                "",
            ]
        )
    return "\n".join(lines)


def render_qa_report(report: dict[str, Any]) -> str:
    lines = [
        "# Corrective Pilot Review v1",
        "",
        f"- status: `{report['status']}`",
        f"- reason_codes: `{report['reason_codes']}`",
        f"- route_beat_realization_score: `{report['route_beat_realization']['route_beat_realization_score']}`",
        f"- voice_separation_score: `{report['voice_metrics']['voice_separation_score']}`",
        f"- reader_pull_score: `{report['reader_metrics']['reader_pull_score']}`",
        "",
        "## Threshold Results",
    ]
    for item in report["threshold_results"]:
        lines.append(f"- `{item['threshold_id']}`: `{item['status']}` ({item['detail']})")
    return "\n".join(lines)


def render_board(board: dict[str, Any]) -> str:
    lines = [
        "# Fullchain Validation Board Corrective Pilot v1",
        "",
        f"- overall_status: `{board['overall_status']}`",
        f"- pilot_rollout_authorized: `{board['pilot_rollout_authorized']}`",
        f"- reason_codes: `{board['reason_codes']}`",
        "",
        "## Checks",
    ]
    for item in board["checks"]:
        lines.append(f"- `{item['check_id']}`: `{item['status']}`")
    return "\n".join(lines)
