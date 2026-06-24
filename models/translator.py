"""
models/translator.py  —  CPU-Optimized
Uses deep-translator (Google Translate) — no model download, works on CPU instantly.
"""
from __future__ import annotations
import logging
import copy
import time

logger = logging.getLogger(__name__)


def translate_text(text: str, src_lang: str, tgt_lang: str) -> str:
    if src_lang == tgt_lang or not text.strip():
        return text

    # Google Translate via deep-translator (free, no API key)
    try:
        from deep_translator import GoogleTranslator  # type: ignore
        result = GoogleTranslator(source=src_lang, target=tgt_lang).translate(text)
        return result or text
    except Exception as exc:
        logger.warning("Google Translate failed: %s", exc)

    # Last resort: tag mock
    tag = {"ur": "[اردو]", "zh": "[中文]", "ko": "[한국어]", "th": "[ไทย]", "en": "[EN]"}.get(tgt_lang, f"[{tgt_lang}]")
    return f"{tag} {text}"


def translate_segments(segments: list[dict], src_lang: str, tgt_lang: str) -> list[dict]:
    translated = []
    for i, seg in enumerate(segments):
        new_seg = copy.deepcopy(seg)
        original = seg.get("text", "")
        new_seg["original_text"] = original
        new_seg["text"] = translate_text(original, src_lang, tgt_lang)
        translated.append(new_seg)
        time.sleep(0.3)   # polite rate-limit for free Google Translate
        logger.debug("[%d/%d] %s → %s", i+1, len(segments), original[:30], new_seg["text"][:30])

    logger.info("Translated %d segments (%s→%s)", len(translated), src_lang, tgt_lang)
    return translated
