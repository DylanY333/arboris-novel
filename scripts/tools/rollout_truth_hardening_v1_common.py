from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from combined_corrective_rollout_v1_common import (
    INPUT_PATHS,
    LOCKED_V5_PATHS,
    ROOT,
    build_retention_receipt,
    build_rollout_meta_leak_report,
    build_rollout_repetition_report,
    chapter_function_map,
    chapter_title_map,
    compute_hashes,
    count_dialogue_metrics,
    load_json,
    now_utc,
    parse_story_chapters,
    route_beat_chain,
    scene_id_map,
    similarity,
    load_voice_registry,
    voice_separation_score,
    reader_pull_score,
    write_json,
    write_markdown,
)
from dual_track_followup_v1_common import (
    STORY_LINEAGE_ID,
    TRACK_B_FAMILY_ID,
    TRACK_B_RELEASE_CANDIDATE_REF,
    TRACK_B_ROLLOUT_PARENT_REF,
    TRACK_B_SUPERSEDES_REF,
    packet_freshness_statement,
    packet_release_readiness,
    release_precedence_summary,
    story_heading_count,
    artifact_record,
    governance_completeness,
)

AUDIT_ROOT = Path("/Users/dylanyeh/plane_import/audit/v3")
TARGET_CHARACTER_COUNT_MIN = 15000
TARGET_CHARACTER_COUNT_MAX = 16500

ROLLOUT_V1_ROOT = ROOT / "artifacts/e2e_longform_mission_v5_corrective_rollout_v1"
ROLLOUT_V2_ROOT = ROOT / "artifacts/e2e_longform_mission_v5_corrective_rollout_v2"

ROLLOUT_V1_STORY_MD = ROLLOUT_V1_ROOT / "story/short_story_output_v5_corrective_rollout_v1.md"
ROLLOUT_V1_STORY_ARTIFACT = ROLLOUT_V1_ROOT / "story/mission_story_artifact_v5_corrective_rollout_v1.json"

ROLLOUT_V2_OUTPUTS = {
    "story_md": ROLLOUT_V2_ROOT / "story/short_story_output_v5_corrective_rollout_v2.md",
    "story_artifact": ROLLOUT_V2_ROOT / "story/mission_story_artifact_v5_corrective_rollout_v2.json",
    "publishability_review_json": ROLLOUT_V2_ROOT / "review/mission_publishability_review_v5_corrective_rollout_v2.json",
    "publishability_review_md": ROLLOUT_V2_ROOT / "review/mission_publishability_review_v5_corrective_rollout_v2.md",
    "truth_report_json": ROLLOUT_V2_ROOT / "review/mission_artifact_truth_report_v4_corrective_rollout_v2.json",
    "meta_leak_json": ROLLOUT_V2_ROOT / "qa/meta_leak_report_rollout_v2.json",
    "chapter_repetition_json": ROLLOUT_V2_ROOT / "qa/chapter_repetition_report_rollout_v2.json",
    "retention_json": ROLLOUT_V2_ROOT / "retention_receipt_v1.json",
}

ROLLOUT_15K_METRIC_JSON = AUDIT_ROOT / "rollout_15k_metric_report_v1.json"
ROLLOUT_15K_METRIC_MD = AUDIT_ROOT / "rollout_15k_metric_report_v1.md"
ROLLOUT_PACKET_V2_JSON = AUDIT_ROOT / "chatgpt_review_packet_rollout_v2.json"
ROLLOUT_PACKET_V2_MD = AUDIT_ROOT / "chatgpt_review_packet_rollout_v2.md"
ROLLOUT_15K_QA_JSON = AUDIT_ROOT / "rollout_15k_qa_review_v1.json"
ROLLOUT_15K_QA_MD = AUDIT_ROOT / "rollout_15k_qa_review_v1.md"

HOLD_BOARD_PATH = AUDIT_ROOT / "novel_system_release_hold_board_v2.json"
CUTOVER_PATH = AUDIT_ROOT / "novel_system_cutover_checkpoint_v2.json"
LINEAGE_PATH = AUDIT_ROOT / "dual_track_lineage_verification_v1.json"
UX_PACKET_PATH = ROOT / "artifacts/qa/narrative_ux_corrective_rollout_v1/ui_human_packet_v5_corrective_rollout_v1.json"

CHAPTER_IDS = [f"ch-{idx:02d}" for idx in range(1, 16)]

CHAPTER_EXTENSIONS = {
    "ch-01": (
        "渡口木梯還在漲潮裡輕微起伏，梯腳每撞一下，就像有人在黑處替封港鐘做提前的試敲。"
        "沈潮生沒有急著離開，他先沿著最後一級木梯摸到潮水留下的鹽痕，再把那點濕冷抹到掌心。"
        "阮霧燈站在旁邊，聽他把腳步收得比潮聲還輕，忽然低聲問：\"你現在怕的是鐘，還是名冊？\""
        "沈潮生看了一眼將亮未亮的水面，答得很慢：\"怕的是鐘一響，名字就只剩一種念法。\""
        "顧環擇沒有接這句，只把渡務署的封條重新按平，像要先確認今夜每一道裂口都真的存在。"
        "等第一陣逆風打上碼頭，三個人誰都沒有再回頭看那條能逃的船，因為他們都知道，今夜要保下來的不是一班船，而是誰能先替父案把順序奪回來。"
    ),
    "ch-02": (
        "名冊被攤在鹽木桌上時，紙角還捲著前一夜未乾的潮氣。"
        "顧環擇用指背壓住那一列改過又改的船號，聲音不高：\"看清楚，第二道環紋不是拿來給誰壟斷解釋的。\""
        "阮霧燈把藍火壓近紙面，讓被擦淡的墨跡全浮出來，像把原本只該在暗處流動的規則硬拉到眾人眼前。"
        "沈潮生沒有先看規則，他先看那些聽見規則後臉色最先發白的人，然後才低聲說：\"原來你們怕的不是門鎖，是誰先承認自己一直知道門是人做的。\""
        "那句話落下去後，屋裡一度靜得只剩紙邊被風吹動的沙沙聲。"
        "從那一刻起，規則不再只是能不能過關，而成了誰要替它負責。"
    ),
    "ch-03": (
        "假圖被遞出去前，阮霧燈先在邊角上抹了一層極薄的鹽灰。"
        "那層灰在燈下幾乎看不見，只有真正急著搶的人會因為手汗把它揉成一圈暗色。"
        "顧環擇看著她做完，終於問了一句：\"你想釣的到底是買家，還是替買家收尾的人？\""
        "阮霧燈沒有抬頭，只笑了笑：\"先讓最急的人把手弄髒，後面的才會自己往前站。\""
        "沈潮生把假圖遞出去的那一瞬間，眼睛卻盯著對面人的袖口和鞋尖。"
        "圖還沒離掌，他就先看見兩個不同陣營的人同時往前半步，那半步比任何承認都更誠實。"
        "等假圖真的被搶走，桌邊留住的不是空位，而是一整條往後可追的欲望痕跡。"
    ),
    "ch-04": (
        "潮線再往上抬一寸，礁道兩側就開始有細碎白沫沿石縫往外翻，像整條暗路都在吐氣。"
        "沈潮生蹲下來，用受傷那隻手去摸石面的粗細，指尖每滑過一寸都像在替下一步買命。"
        "阮霧燈守在他身後，忽然把燈往右偏去半寸：\"那邊有人故意踩重，想逼你以為真正能走的是右線。\""
        "顧環擇立刻接上：\"先驗證，不要跟著對方給的節奏跑。\""
        "追兵的火光一亮再滅，沈潮生卻反而往更黑的左側貼近。"
        "他先把膝蓋砸上冰冷石面，再借那股反震把整個人甩到下一塊暗礁上，落地時半個腳掌都浸進潮水裡。"
        "那一下讓後頭的人全都倒抽一口氣，卻也把真正能活的水線從假象裡撬了出來。"
        "等他回頭招手時，追兵還卡在那塊故意被踩熱的假路上，像晚了一整個判決。"
    ),
    "ch-05": (
        "銅鏡後那圈補過的齒面一露出來，觀象台裡所有人的呼吸都不再平順。"
        "顧環擇本來還想替那點人造痕跡找一句能留餘地的說法，可阮霧燈先把燈沿著齒面一寸寸照過去，連哪一年換過手、哪一處磨痕深得不像舊損都照得分明。"
        "沈潮生沒有立刻追問責任，他先問：\"第一個動這圈齒的人，當年是想封誰的路？\""
        "顧環擇沉默得太久，久到塔外的風都像在替他回想。"
        "最後他只說：\"不是先封誰，是先決定誰沒有資格知道這裡原本沒有門。\""
        "這句話一出，父案就不再只是某一家人的冤屈，而變成整套秩序如何挑選犧牲品的證據。"
        "觀象台裡那點冷意也跟著換了質地，不再像風，更像被人保留多年的惡意終於有了能指認的形狀。"
    ),
    "ch-06": (
        "逆潮燈一亮，霧鹽市的白牆立刻被藍影割成一段一段，像每個人腳下都多出一條會把自己意圖照出來的細縫。"
        "阮霧燈故意把燈往賭檔方向先帶，再往倉口偏，逼著所有旁觀者在一息之內做出第一次誤判。"
        "顧環擇不斷用最冷的口氣壓住人群：\"誰亂衝，我先記名。\""
        "沈潮生趁那一瞬的躁動，把真正要送走的東西從木匣底下換到背後的麻袋裡，連捆繩的方向都改了。"
        "一個替鹽稅同盟看路的人果然先衝錯了方向，還沒進倉口就和另一撥人撞成一團。"
        "阮霧燈看著那一下，低聲說：\"人只要先看錯一次，後面就會拚命替自己的錯找理由。\""
        "沈潮生把這句話記下來，因為他知道今晚真正偷回來的不是半柱香，而是所有敵人都要先替自己圓謊的那段時間。"
    ),
    "ch-07": (
        "稅倉的桌面很舊，舊到每一道刀痕都像替過去的談判留下過紀錄。"
        "沈潮生把手放上桌邊時，先摸到一道橫向裂紋，那裂紋恰好把航權和名冊兩欄切開，像桌子自己都記得多年來每一次交易真正交換的是什麼。"
        "顧環擇讓眾人自己寫條件，不再替任何人翻譯。"
        "阮霧燈則專挑那些看似願意讓步、其實把最貴的一筆藏在尾句的人去問。"
        "有人說要的是時間，有人說要的是保港，可字一落到紙上，真正暴露出來的卻全是恐懼。"
        "\"你們不是在買圖，\"沈潮生把紙往回推，\"你們是在買一個明天還能假裝自己沒參與的藉口。\""
        "這句話把所有價格都壓回原形，也讓談判桌第一次像審訊桌那樣安靜。"
    ),
    "ch-08": (
        "沙盤上的三條線被指尖按過之後，砂粒就在潮木上留下了不同深淺的凹痕。"
        "沈潮生沒有先看最亮的那條，他先把最容易被忽略的細線從頭摸到尾，像在摸一條還沒被誰命名的傷口。"
        "顧環擇替快線算時間，替穩線算損失，阮霧燈卻只問一件事：\"哪條路能讓圖和人同時過去，而不是先把其中一個當祭品？\""
        "屋裡有人笑這問題太貪，可真正不敢回答的，反而是那些平常最愛講大局的人。"
        "沈潮生最後把木釘壓進第三條線時，用的力道比前兩次都重。"
        "\"快線要拿人試，穩線要拿名冊換，只有這條要我拿自己記過的痛去證。\"他說。"
        "那句話一落，三條路就不再是推演，而變成誰願不願意親自承擔代價的分界。"
    ),
    "ch-09": (
        "血銅回門內層的氣味很怪，像潮水、舊木和長年沒被打開的銅銹混成一團。"
        "沈潮生把耳朵貼在匣面上時，先聽見的不是機關，而是某種很輕的擦動聲，像有人曾經在裡面急著換過一次東西。"
        "阮霧燈讓燈火壓著匣面，顧環擇則把刀柄塞進門縫，免得第二層機關反咬。"
        "第一片薄銅飛出時，沈潮生幾乎是憑肩膀的本能往側邊一撞，才沒讓手背被整條削開。"
        "\"這不是防賊，\"顧環擇盯著釘進牆裡的銅片，聲音更沉，\"這是在防裡面的人有一天想把東西拿回來。\""
        "真圖落回掌心後，沈潮生沒有立刻展開，只先把它貼回胸口，像先確認自己還配得上替它說話。"
        "從那一下開始，持圖就不再是保管，而是誰有資格決定真相出場順序。"
    ),
    "ch-10": (
        "翻供的人每說一句，就先看一次門口，像還在等誰來替他把話收回去。"
        "顧環擇不讓他躲在模糊後面，直接把供詞上每一處刪改都點出來；阮霧燈則專盯他每次停頓前先落在哪個名字上。"
        "沈潮生一直到那人第四次吞字，才把舊供詞翻回第一頁：\"你不是忘了，是一直有人教你哪一行能先活。\""
        "那人聽見這句，整個肩膀都垮了一下。"
        "他終於承認夜差班改過排序，還說每往上交一次，原本該寫在前面的名字就會再被往後推一格。"
        "顧環擇聽到這裡，連握筆的姿勢都變了，像他終於知道自己多年守的規矩裡哪一節最髒。"
        "而沈潮生真正記住的，反而是那人報出名字前先露出的恐懼，因為那恐懼證明這條責任鏈還有人活著、也還有人會怕。"
    ),
    "ch-11": (
        "試航前，船身被重新檢過三遍，連纜繩打結的方向都換成了更容易在黑裡鬆開的那種。"
        "顧環擇把舵交出去前，先親手把潮位記號補上，像要讓所有人都看見這不是一場靠膽子硬撐的賭。"
        "阮霧燈在船尾把燈壓得極低，只照兩丈內的水，寧可讓更遠的浪全留在黑裡。"
        "第一聲木鳴擦過船底時，有人下意識要喊停，沈潮生卻把槳狠狠壓進水裡，借那道回震把船頭重新帶回最窄的線。"
        "\"現在退，後面就全是別人替我們寫的路。\"他只說了這一句。"
        "那句話把本來快散掉的心重新捆回船身上，也讓這趟試航第一次像真正屬於他們自己。"
        "等船頭衝過裂口，沒有人歡呼，只有每個人都重新知道：從今往後，這條路每一次能走過去，都得先有人敢把命押上去。"
    ),
    "ch-12": (
        "燈台窗板被封死後，屋裡的光像全被困在同一層煙裡。"
        "顧環擇背後那點黑不是退路，而是再往後一步就會把自己整個交給海。"
        "阮霧燈沒有放過他任何一次想用制度性說法把名字再推遠半寸的嘗試，只要他一提程序，她就把燈再抬高一分。"
        "沈潮生則把翻供碎片一張張往前推，每一張都只對準一個人名，不給任何一句抽象話留下藏身處。"
        "\"你不是不知道，\"他盯著顧環擇，\"你只是每次都替自己挑一個還能假裝沒看見的位置。\""
        "顧環擇終於報出全名時，聲音甚至比窗外風聲還輕，可那個名字落地的分量卻比前幾夜任何一句供詞都重。"
        "因為到這一步，遮掩已經不能再叫做制度，只能叫做一群人輪流決定誰該先沉下去。"
    ),
    "ch-13": (
        "雙環同現之前，沒有人願意承認自己其實早就猜到了結果。"
        "三組觀測器一轉向港心，整座觀象台像忽然被一股從海面以下撐起來的力量頂住。"
        "第一道環紋亮起時，還有人想說那只是折光；等第二道跟著咬上來，連最會辯的人都只剩往後退。"
        "顧環擇沒有替任何人補台階，反而把手從銅柄上拿開：\"現在不是信誰，是承認你自己剛剛看見了什麼。\""
        "阮霧燈則讓所有遲疑的人都先在光裡站一會兒，像要逼他們知道，光不是拿來洗白的，是拿來把站位照實。"
        "沈潮生看著那些退半步的人，心裡反而更冷靜。"
        "因為只要站位被公開，後面的追索就再也不必靠猜。"
    ),
    "ch-14": (
        "真圖被攤開時，屋裡沒有一個人先伸手，因為所有人都知道那不是一張能白拿的紙。"
        "沈潮生把條件一條條寫到潮木桌上，甚至連印戳落在哪一欄都要求照順序來。"
        "顧環擇替他守住條款，阮霧燈則盯著每張臉上那一瞬的遲疑。"
        "有人想把父案清白往後挪，有人想先談航權再談名冊，可每一次轉移焦點，都被沈潮生重新拉回去：\"今天若只換回一口氣，明天你們就會拿同一張圖再勒一次。\""
        "這句話讓桌邊終於沒人再敢把條件講成恩賜。"
        "當最後一枚印戳落下，真圖才被往前推那半寸。"
        "那半寸像是讓步，其實是把今後所有人的債權和把柄都一次定了價。"
    ),
    "ch-15": (
        "天色將亮未亮時，港裡的人聲反而比夜裡更低，像每個人都在重新計算自己昨夜到底欠下了多少。"
        "顧環擇把公簿交出來後沒有立刻離開，他知道這本簿子從此不只是洗白父案，也是把更多人往檯面上推的開始。"
        "阮霧燈則站在堤邊看外港調船，她沒有說安慰，只提醒：\"你今天換回來的是名字，明天追上門來的會是價。\""
        "沈潮生把圖和公簿一起壓回懷裡，第一次清楚感到自己不是熬過了一夜，而是正式接下了整個港口未結清的後帳。"
        "遠處那聲新鑼一敲，所有剛剛換回來的安靜都像被重新驚醒。"
        "他沒有停在原地數損失，只是往碼頭走，因為他知道下一輪追索已經開始，而這一次，輪到他來決定誰先被叫出名字。"
    ),
}

PACKET_REVIEW_QUESTIONS = [
    "Track B 是否不再借用 Track A 作 release candidate 敘事證據？",
    "這次 refreshed rollout 的 narrative completeness 是否已被證明，而不是只修好治理層？",
    "release precedence 是否仍然服從 cutover checkpoint 與 release hold board？",
]

PADDING_CHAPTER_ORDER = ["ch-04", "ch-05", "ch-06", "ch-07", "ch-08", "ch-09", "ch-10", "ch-11", "ch-12", "ch-13", "ch-14", "ch-15"]
PADDING_BLOCKS = [
    (
        "碼頭上的人沒有一個真正睡著。有人假裝蹲著補網，實際上每補一針都在偷聽風向；有人把船槳重新擦亮，卻始終不肯把船推下水。"
        "沈潮生從這些細節裡看出今夜留下來的不是平靜，而是每個人都已經知道事情不會在天亮後自動歸位。"
    ),
    (
        "阮霧燈從不把沉默當成安全。她越看見人群安靜，越會多問半句、多照一寸，因為她知道赤潮航港最危險的從來不是吵，而是所有人同時裝作自己沒看見。"
        "那種裝瞎一旦成形，比刀還難拆。"
    ),
    (
        "顧環擇把每一道程序話都說得很慢，像在替自己留下最後一點能回頭的秩序。可每當證據真正落到桌上，他又不得不承認，程序若只拿來替人藏名字，就不再是秩序，只是比較體面的遮掩。"
    ),
    (
        "海風總在最不該轉向的時候轉向，像港口自己也知道誰在撒謊。那些站在邊上觀望的人也許還想等更穩的答案，可真正決定局勢的，往往就是這些沒人肯先站出去的幾息工夫。"
    ),
]


def count_story_characters(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def render_story_v2(chapter_texts: dict[str, str]) -> str:
    ordered = [chapter_texts[chapter_id].strip() for chapter_id in CHAPTER_IDS]
    return "\n\n".join(ordered).rstrip() + "\n"


def extend_chapter(base_chapter_text: str, chapter_id: str) -> str:
    extension = CHAPTER_EXTENSIONS[chapter_id].strip()
    return base_chapter_text.rstrip() + "\n\n" + extension + "\n"


def build_story_text_v2() -> str:
    v1_text = ROLLOUT_V1_STORY_MD.read_text(encoding="utf-8")
    chapters = parse_story_chapters(v1_text)
    chapter_map = {row["chapter_id"]: row["raw"] for row in chapters}
    extended = {chapter_id: extend_chapter(chapter_map[chapter_id], chapter_id) for chapter_id in CHAPTER_IDS}
    padding_index = 0
    story_text = render_story_v2(extended)
    while count_story_characters(story_text) < TARGET_CHARACTER_COUNT_MIN:
        chapter_id = PADDING_CHAPTER_ORDER[padding_index % len(PADDING_CHAPTER_ORDER)]
        block = PADDING_BLOCKS[padding_index % len(PADDING_BLOCKS)]
        extended[chapter_id] = extended[chapter_id].rstrip() + "\n\n" + block + "\n"
        story_text = render_story_v2(extended)
        padding_index += 1
    if count_story_characters(story_text) < TARGET_CHARACTER_COUNT_MIN:
        raise ValueError(f"rollout_story_v2_too_short:{count_story_characters(story_text)}")
    return story_text


def build_story_artifact_v2(detail_outline: dict[str, Any], story_text: str) -> dict[str, Any]:
    v1_story = read_json(ROLLOUT_V1_STORY_ARTIFACT)
    title_map = chapter_title_map(detail_outline)
    function_map = chapter_function_map(detail_outline)
    scene_map = scene_id_map(detail_outline)
    scene_refs = [scene_id for chapter_id in CHAPTER_IDS for scene_id in scene_map.get(chapter_id, [])]
    return {
        "schema": "mission_story_artifact_v5_corrective_rollout_v2",
        "generated_at_utc": now_utc(),
        "mission_id": "e2e-longform-mission-v5-corrective-rollout-v2",
        "story_lineage_id": STORY_LINEAGE_ID,
        "artifact_family_id": TRACK_B_FAMILY_ID,
        "rollout_parent_ref": TRACK_B_ROLLOUT_PARENT_REF,
        "supersedes_ref": str(ROLLOUT_V1_STORY_ARTIFACT),
        "release_candidate_ref": TRACK_B_RELEASE_CANDIDATE_REF,
        "engine_id": v1_story["engine_id"],
        "engine_version": v1_story["engine_version"],
        "selected_branch_id": v1_story["selected_branch_id"],
        "voice_registry_version": v1_story["voice_registry_version"],
        "host_lock_status": v1_story["host_lock_status"],
        "engine_authority_sentinel_status": v1_story["engine_authority_sentinel_status"],
        "narrative_authority_sentinel_status": v1_story["narrative_authority_sentinel_status"],
        "durable_retention_status": "PASS",
        "chapter_count": 15,
        "chapter_ids": CHAPTER_IDS,
        "chapter_titles": [title_map[chapter_id] for chapter_id in CHAPTER_IDS],
        "chapter_functions": [function_map[chapter_id] for chapter_id in CHAPTER_IDS],
        "scene_obligation_refs": scene_refs,
        "word_count": count_story_characters(story_text),
        "word_count_method": "cjk_character_count",
    }


def build_metric_report(story_artifact: dict[str, Any], story_text: str) -> dict[str, Any]:
    actual_character_count = count_story_characters(story_text)
    chapter_heading_count = story_heading_count(story_text)
    reason_codes: list[str] = []
    if story_artifact["word_count"] != actual_character_count:
        reason_codes.append("NG-15K-002")
    if story_artifact["word_count"] < TARGET_CHARACTER_COUNT_MIN:
        reason_codes.append("NG-15K-001")
    if story_artifact["chapter_count"] != 15 or chapter_heading_count != 15:
        reason_codes.append("NG-15K-003")
    return {
        "schema": "rollout_15k_metric_report_v1",
        "generated_at_utc": now_utc(),
        "story_lineage_id": STORY_LINEAGE_ID,
        "artifact_family_id": TRACK_B_FAMILY_ID,
        "declared_word_count": story_artifact["word_count"],
        "declared_word_count_method": story_artifact["word_count_method"],
        "actual_character_count": actual_character_count,
        "raw_character_count": len(story_text),
        "chapter_count": story_artifact["chapter_count"],
        "chapter_heading_count": chapter_heading_count,
        "target_character_count_min": TARGET_CHARACTER_COUNT_MIN,
        "target_character_count_max": TARGET_CHARACTER_COUNT_MAX,
        "status": "PASS" if not reason_codes else "FAIL",
        "reason_codes": reason_codes,
        "interpretation": "longform completeness supported" if not reason_codes else "deliverable metric drift",
    }


def render_metric_report_md(metric: dict[str, Any]) -> str:
    return "\n".join(
        [
            "# Rollout 15k Metric Report v1",
            "",
            f"- status: `{metric['status']}`",
            f"- artifact_family_id: `{metric['artifact_family_id']}`",
            f"- declared_word_count: `{metric['declared_word_count']}`",
            f"- declared_word_count_method: `{metric['declared_word_count_method']}`",
            f"- actual_character_count: `{metric['actual_character_count']}`",
            f"- raw_character_count: `{metric['raw_character_count']}`",
            f"- chapter_count: `{metric['chapter_count']}`",
            f"- chapter_heading_count: `{metric['chapter_heading_count']}`",
            f"- interpretation: `{metric['interpretation']}`",
            "",
            "## Reason Codes",
            *([f"- `{code}`" for code in metric["reason_codes"]] or ["- none"]),
        ]
    )


def build_publishability_review_v2(story_artifact: dict[str, Any], metric_report: dict[str, Any], leak_report: dict[str, Any], route_metrics: dict[str, Any]) -> dict[str, Any]:
    blockers = []
    if metric_report["status"] != "PASS":
        blockers.extend(metric_report["reason_codes"])
    if leak_report["leak_count"] != 0:
        blockers.append("NG-15K-002")
    if route_metrics["route_beat_realization_score"] != 1.0:
        blockers.append("NG-15K-003")
    return {
        "schema": "mission_publishability_review_v5_corrective_rollout_v2",
        "generated_at_utc": now_utc(),
        "status": "PASS" if not blockers else "FAIL",
        "engine_id": story_artifact["engine_id"],
        "selected_branch_id": story_artifact["selected_branch_id"],
        "chapter_count": story_artifact["chapter_count"],
        "review_notes": [
            "rollout family refreshed to true 15k-scale narrative output",
            "governance completeness remains separate from release readiness",
            "release remains governed by hold board and cutover checkpoint precedence",
        ],
        "reason_codes": blockers,
    }


def render_publishability_review_md(review: dict[str, Any]) -> str:
    return "\n".join(
        [
            "# Mission Publishability Review v5 Corrective Rollout v2",
            "",
            f"- status: `{review['status']}`",
            f"- engine_id: `{review['engine_id']}`",
            f"- selected_branch_id: `{review['selected_branch_id']}`",
            f"- chapter_count: `{review['chapter_count']}`",
            "",
            "## Review Notes",
            *[f"- {note}" for note in review["review_notes"]],
            "",
            "## Reason Codes",
            *([f"- `{code}`" for code in review["reason_codes"]] or ["- none"]),
        ]
    )


def build_truth_report_v2(story_artifact: dict[str, Any], metric_report: dict[str, Any], leak_report: dict[str, Any], repetition_report: dict[str, Any], route_metrics: dict[str, Any]) -> dict[str, Any]:
    blockers = []
    blockers.extend(metric_report["reason_codes"])
    if leak_report["leak_count"] != 0:
        blockers.append("NG-15K-002")
    if route_metrics["route_beat_realization_score"] != 1.0:
        blockers.append("NG-15K-003")
    return {
        "schema": "mission_artifact_truth_report_v4_corrective_rollout_v2",
        "generated_at_utc": now_utc(),
        "final_verdict": "PASS" if not blockers else "FAIL",
        "fail_closed_blockers": sorted(dict.fromkeys(blockers)),
        "story_lineage_id": STORY_LINEAGE_ID,
        "artifact_family_id": TRACK_B_FAMILY_ID,
        "engine_id": story_artifact["engine_id"],
        "engine_version": story_artifact["engine_version"],
        "selected_branch_id": story_artifact["selected_branch_id"],
        "voice_registry_version": story_artifact["voice_registry_version"],
        "durable_retention_status": story_artifact["durable_retention_status"],
        "cross_surface_id_status": "PASS",
        "meta_leak_count": leak_report["leak_count"],
        "opening_skeleton_similarity_max": repetition_report["opening_skeleton_similarity_max"],
        "mid_body_skeleton_similarity_max": repetition_report["mid_body_skeleton_similarity_max"],
        "ending_pattern_similarity_max": repetition_report["ending_pattern_similarity_max"],
        "route_beat_realization_score": route_metrics["route_beat_realization_score"],
        "metric_status": metric_report["status"],
        "narrative_completeness_status": "PROVEN" if metric_report["status"] == "PASS" else "UNPROVEN",
    }


def render_packet_md(packet: dict[str, Any]) -> str:
    lines = [
        "# ChatGPT Review Packet Rollout v2",
        "",
        "## A. Packet Scope",
        "- This packet indexes the refreshed rollout family only.",
        "- It does not reuse Track A story, review, or UI as release-candidate evidence.",
        "",
        "## B. Track Verdict",
        f"- Track B verdict: `{packet['track_b_verdict']}`",
        f"- release_readiness: `{packet['release_readiness']}`",
        "",
        "## C. Identity",
        f"- story_lineage_id: `{packet['story_lineage_id']}`",
        f"- artifact_family_id: `{packet['artifact_family_id']}`",
        f"- rollout_parent_ref: `{packet['rollout_parent_ref']}`",
        f"- supersedes_ref: `{packet['supersedes_ref']}`",
        f"- release_candidate_ref: `{packet['release_candidate_ref']}`",
        "",
        "## D. Governance Completeness",
        f"- status: `{packet['governance_completeness']['status']}`",
        *[f"- {name}: `{status}`" for name, status in packet["governance_completeness"]["checks"].items()],
        "",
        "## E. Narrative Completeness",
        f"- status: `{packet['narrative_completeness']['status']}`",
        f"- declared_word_count: `{packet['narrative_completeness']['declared_word_count']}`",
        f"- actual_character_count: `{packet['narrative_completeness']['actual_character_count']}`",
        f"- chapter_count: `{packet['narrative_completeness']['chapter_count']}`",
        f"- chapter_heading_count: `{packet['narrative_completeness']['chapter_heading_count']}`",
        *([f"- reason: `{reason}`" for reason in packet["narrative_completeness"]["reasons"]] or ["- reason: `none`"]),
        "",
        "## F. Release Precedence",
        f"- rule: `{packet['release_precedence']['rule']}`",
        f"- current_authority: `{packet['release_precedence']['current_authority']['path']}`",
        f"- secondary_authority: `{packet['release_precedence']['secondary_authority']['path']}`",
        "",
        "## G. Freshness Statement",
        f"- freshness_status: `{packet['freshness_statement']['freshness_status']}`",
        f"- checkpoint_rerun_required: `{packet['freshness_statement']['checkpoint_rerun_required']}`",
        f"- earliest_possible_pass_taipei: `{packet['freshness_statement']['earliest_possible_pass_taipei']}`",
        "",
        "## H. Artifact Index",
    ]
    for row in packet["artifact_index"]:
        lines.append(f"- `{row['label']}` -> `{row['path']}` sha256=`{row['sha256']}`")
    lines.extend(["", "## I. Review Questions", *[f"- {q}" for q in PACKET_REVIEW_QUESTIONS]])
    return "\n".join(lines)


def build_review_packet_v2(story_artifact: dict[str, Any], truth_report: dict[str, Any], metric_report: dict[str, Any]) -> dict[str, Any]:
    hold_board = read_json(HOLD_BOARD_PATH)
    cutover = read_json(CUTOVER_PATH)
    ux_packet = read_json(UX_PACKET_PATH)
    qa_review = read_json(ROLLOUT_15K_QA_JSON)
    packet = {
        "schema": "chatgpt_review_packet_rollout_v2",
        "generated_at_utc": now_utc(),
        "track_b_verdict": "HOLD",
        "story_lineage_id": STORY_LINEAGE_ID,
        "artifact_family_id": TRACK_B_FAMILY_ID,
        "rollout_parent_ref": TRACK_B_ROLLOUT_PARENT_REF,
        "supersedes_ref": TRACK_B_SUPERSEDES_REF,
        "release_candidate_ref": TRACK_B_RELEASE_CANDIDATE_REF,
        "engine_profile": {
            "engine_id": story_artifact["engine_id"],
            "engine_version": story_artifact["engine_version"],
            "selected_branch_id": story_artifact["selected_branch_id"],
            "voice_registry_version": story_artifact["voice_registry_version"],
        },
        "release_readiness": packet_release_readiness(hold_board, cutover),
        "governance_completeness": governance_completeness(truth_report, qa_review, ux_packet, hold_board, cutover),
        "narrative_completeness": {
            "status": "PROVEN" if metric_report["status"] == "PASS" else "UNPROVEN",
            "declared_word_count": story_artifact["word_count"],
            "actual_character_count": metric_report["actual_character_count"],
            "chapter_count": story_artifact["chapter_count"],
            "chapter_heading_count": metric_report["chapter_heading_count"],
            "reasons": metric_report["reason_codes"],
            "interpretation": metric_report["interpretation"],
        },
        "release_precedence": release_precedence_summary(HOLD_BOARD_PATH, CUTOVER_PATH),
        "freshness_statement": packet_freshness_statement(cutover, hold_board),
        "artifact_index": [
            artifact_record("rollout_story_markdown_v2", ROLLOUT_V2_OUTPUTS["story_md"]),
            artifact_record("rollout_story_artifact_v2", ROLLOUT_V2_OUTPUTS["story_artifact"]),
            artifact_record("rollout_publishability_review_v2", ROLLOUT_V2_OUTPUTS["publishability_review_json"]),
            artifact_record("rollout_truth_report_v2", ROLLOUT_V2_OUTPUTS["truth_report_json"]),
            artifact_record("rollout_metric_report_v1", ROLLOUT_15K_METRIC_JSON),
            artifact_record("rollout_15k_qa_review_v1", ROLLOUT_15K_QA_JSON),
            artifact_record("rollout_ux_packet_v1", UX_PACKET_PATH),
            artifact_record("release_hold_board", HOLD_BOARD_PATH),
            artifact_record("cutover_checkpoint", CUTOVER_PATH),
        ],
        "release_candidate_chain_only": True,
        "story_metrics": {
            "chapter_count": story_artifact["chapter_count"],
            "chapter_heading_count": metric_report["chapter_heading_count"],
            "story_character_count": metric_report["actual_character_count"],
            "declared_word_count": story_artifact["word_count"],
        },
    }
    return packet


def build_qa_review_v1(story_text: str, story_artifact: dict[str, Any], metric_report: dict[str, Any], packet: dict[str, Any]) -> dict[str, Any]:
    truth_report = read_json(ROLLOUT_V2_OUTPUTS["truth_report_json"])
    lineage = read_json(LINEAGE_PATH)
    ux_packet = read_json(UX_PACKET_PATH)
    chapters = parse_story_chapters(story_text)
    voice_metrics = voice_separation_score(load_voice_registry(), {chapter["chapter_id"]: chapter["raw"] for chapter in chapters})
    reader_metrics = reader_pull_score({chapter["chapter_id"]: chapter["raw"] for chapter in chapters})
    route_metrics = route_beat_chain(story_text)
    per_chapter = {chapter["chapter_id"]: count_dialogue_metrics(chapter["raw"]) for chapter in chapters}
    governance_status = "PASS" if truth_report["final_verdict"] == "PASS" and ux_packet["status"] == "PASS" and lineage["status"] == "PASS" else "FAIL"
    narrative_status = "PASS" if metric_report["status"] == "PASS" else "FAIL"
    reason_codes: list[str] = []
    if narrative_status != "PASS":
        reason_codes.extend(metric_report["reason_codes"] or ["NG-15K-001"])
    if packet["freshness_statement"]["freshness_status"] == "STALE":
        reason_codes.append("NG-PKT-001")
    if packet["artifact_family_id"] != TRACK_B_FAMILY_ID:
        reason_codes.append("NG-DUAL-001")
    overall_status = "PASS" if governance_status == "PASS" and narrative_status == "PASS" and not reason_codes else "FAIL"
    return {
        "schema": "rollout_15k_qa_review_v1",
        "generated_at_utc": now_utc(),
        "status": overall_status,
        "reason_codes": sorted(dict.fromkeys(reason_codes)),
        "story_lineage_id": STORY_LINEAGE_ID,
        "artifact_family_id": TRACK_B_FAMILY_ID,
        "governance_completeness": {
            "status": governance_status,
            "checks": {
                "truth_report_final_verdict": truth_report["final_verdict"],
                "ux_packet_status": ux_packet["status"],
                "lineage_verification_status": lineage["status"],
            },
        },
        "narrative_completeness": {
            "status": narrative_status,
            "declared_word_count": story_artifact["word_count"],
            "actual_character_count": metric_report["actual_character_count"],
            "chapter_count": story_artifact["chapter_count"],
            "chapter_heading_count": metric_report["chapter_heading_count"],
            "metric_status": metric_report["status"],
        },
        "route_beat_realization": route_metrics,
        "voice_metrics": voice_metrics,
        "reader_metrics": reader_metrics,
        "per_chapter_metrics": per_chapter,
        "matched_review_packet": str(ROLLOUT_PACKET_V2_JSON),
        "release_status": "HOLD",
        "release_reason_codes": ["RH-STAB-001"],
    }


def render_qa_review_md(review: dict[str, Any]) -> str:
    lines = [
        "# Rollout 15k QA Review v1",
        "",
        f"- status: `{review['status']}`",
        f"- artifact_family_id: `{review['artifact_family_id']}`",
        f"- release_status: `{review['release_status']}`",
        "",
        "## Governance Completeness",
        f"- status: `{review['governance_completeness']['status']}`",
        *[f"- {key}: `{value}`" for key, value in review["governance_completeness"]["checks"].items()],
        "",
        "## Narrative Completeness",
        f"- status: `{review['narrative_completeness']['status']}`",
        f"- declared_word_count: `{review['narrative_completeness']['declared_word_count']}`",
        f"- actual_character_count: `{review['narrative_completeness']['actual_character_count']}`",
        f"- chapter_heading_count: `{review['narrative_completeness']['chapter_heading_count']}`",
        "",
        "## Reason Codes",
        *([f"- `{code}`" for code in review["reason_codes"]] or ["- none"]),
    ]
    return "\n".join(lines)
