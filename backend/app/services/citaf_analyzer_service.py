from __future__ import annotations

import logging
import re
from typing import List, Optional

from ..schemas.character_patch import CharacterAnalysisResult, CharacterProfilePatch, CITAFSignals

logger = logging.getLogger(__name__)

FEAR_KEYWORDS = ["怕", "恐懼", "擔心", "害怕", "worry", "afraid", "fear"]
ASPIRATION_KEYWORDS = ["想要", "夢想", "渴望", "希望", "wish", "dream", "aspire"]
INSTINCT_KEYWORDS = ["本能", "直覺", "instinct"]
TRIGGER_KEYWORDS = ["觸發", "trigger", "刺激", "被逼", "逼迫", "引發"]
CONTRADICTION_KEYWORDS = ["矛盾", "掙扎", "conflict", "內心拉扯"]
TRAIT_KEYWORDS = ["溫柔", "冷酷", "樂觀", "悲觀", "沖動", "沉穩", "傲慢", "謹慎"]
VOICE_KEYWORDS = ["我覺得", "老子", "本座", "朕", "余", "嗯哼"]
ROLE_KEYWORDS = ["老師", "總裁", "學生", "醫生", "將軍", "門主", "掌門", "CEO", "護士", "律師"]
TAG_KEYWORDS = ["社恐", "卷王", "摸魚", "學霸", "反派", "主角", "搞笑", "多疑", "勇敢"]


class CITAFAnalyzerService:
    """
    Rule-based / heuristic CITAF analyzer producing CharacterProfilePatch + CITAFSignals.
    無外部依賴，僅以關鍵詞判斷。
    """

    def analyze(self, character_name: Optional[str], raw_text: str) -> CharacterAnalysisResult:
        sentences = self._split_sentences(raw_text)
        citaf = self._extract_citaf_signals(sentences)
        patch = self._build_profile_patch(sentences, citaf)
        if character_name:
            patch.identity_core = patch.identity_core or {}
            patch.identity_core.setdefault("name", character_name)
        return CharacterAnalysisResult(patch=patch, citaf=citaf)

    def _split_sentences(self, text: str) -> List[str]:
        parts = re.split(r"[。！？!?\n]+", text)
        return [p.strip() for p in parts if p.strip()]

    def _extract_citaf_signals(self, sentences: List[str]) -> CITAFSignals:
        contradictions: List[str] = []
        instincts: List[str] = []
        triggers: List[str] = []
        aspirations: List[str] = []
        fears: List[str] = []

        def has_any(s: str, keywords: List[str]) -> bool:
            low = s.lower()
            return any(k.lower() in low for k in keywords)

        for sent in sentences:
            if has_any(sent, FEAR_KEYWORDS):
                fears.append(sent)
            if has_any(sent, ASPIRATION_KEYWORDS):
                aspirations.append(sent)
            if has_any(sent, INSTINCT_KEYWORDS):
                instincts.append(sent)
            if has_any(sent, TRIGGER_KEYWORDS):
                triggers.append(sent)
            if has_any(sent, CONTRADICTION_KEYWORDS):
                contradictions.append(sent)

        return CITAFSignals(
            contradictions=contradictions,
            instincts=instincts,
            triggers=triggers,
            aspirations=aspirations,
            fears=fears,
        )

    def _build_profile_patch(self, sentences: List[str], citaf: CITAFSignals) -> CharacterProfilePatch:
        identity_core = {}
        psychology = {}
        voice = {}
        tags: List[str] = []

        for sent in sentences:
            for kw in TRAIT_KEYWORDS:
                if kw in sent:
                    psychology.setdefault("traits", []).append(kw)
            for kw in VOICE_KEYWORDS:
                if kw in sent:
                    voice.setdefault("style", []).append(f"口吻: {kw}")
            for kw in ROLE_KEYWORDS:
                if kw in sent:
                    identity_core.setdefault("roles", []).append(kw)
            for kw in TAG_KEYWORDS:
                if kw in sent:
                    tags.append(kw)

        patch = CharacterProfilePatch(
            identity_core=identity_core or None,
            psychology=psychology or None,
            voice=voice or None,
            citaf=citaf,
            tags=tags or None,
        )
        return patch


_shared_citaf_analyzer: Optional[CITAFAnalyzerService] = None


def get_citaf_analyzer_service() -> CITAFAnalyzerService:
    global _shared_citaf_analyzer
    if _shared_citaf_analyzer is None:
        _shared_citaf_analyzer = CITAFAnalyzerService()
    return _shared_citaf_analyzer
