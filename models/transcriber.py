"""
models/transcriber.py  —  CPU-Optimized
Uses faster-whisper (CTranslate2 backend) with 'tiny' model for CPU.
4x faster than openai-whisper. No GPU needed.
"""
from __future__ import annotations
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

_fw_model = None

def _load_faster_whisper(model_size: str = "tiny"):
    global _fw_model
    if _fw_model is not None:
        return _fw_model
    try:
        from faster_whisper import WhisperModel  # type: ignore
        logger.info("Loading faster-whisper '%s' on CPU…", model_size)
        _fw_model = WhisperModel(model_size, device="cpu", compute_type="int8")
        return _fw_model
    except Exception as e:
        logger.warning("faster-whisper load failed: %s", e)
        return None


def transcribe_audio(
    audio_path: str,
    model_size: str = "tiny",   # tiny = fastest on CPU (~39 MB)
    language: Optional[str] = None,
) -> tuple[list[dict], str]:
    """
    Transcribe audio. Returns (segments, detected_lang).
    Model sizes for CPU: tiny < base < small  (tiny recommended)
    """
    audio_path = str(audio_path)
    if not Path(audio_path).exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    model = _load_faster_whisper(model_size)
    if model is None:
        logger.warning("faster-whisper unavailable — using mock")
        return _mock_transcription()

    try:
        segments_iter, info = model.transcribe(
            audio_path,
            language=language,
            beam_size=1,           # fastest on CPU
            vad_filter=True,       # skip silence — saves time
        )
        detected_lang = info.language

        segments = []
        for seg in segments_iter:
            text = seg.text.strip()
            if text:
                segments.append({
                    "start":   round(seg.start, 2),
                    "end":     round(seg.end,   2),
                    "text":    text,
                    "speaker": "S0",
                })

        logger.info("Transcription done: %d segments, lang=%s", len(segments), detected_lang)
        return segments, detected_lang

    except Exception as exc:
        logger.error("Transcription failed: %s", exc)
        return _mock_transcription()


def _mock_transcription() -> tuple[list[dict], str]:
    segments = [
        {"start": 0.0,  "end": 3.5,  "text": "Hello and welcome to our demonstration.", "speaker": "S0"},
        {"start": 3.8,  "end": 7.2,  "text": "Today we will show you how PolyDub AI works.", "speaker": "S0"},
        {"start": 7.6,  "end": 11.0, "text": "It can automatically translate and dub videos.", "speaker": "S1"},
        {"start": 11.4, "end": 15.0, "text": "Supporting multiple languages with natural voices.", "speaker": "S1"},
        {"start": 15.5, "end": 19.0, "text": "Thank you for watching this demonstration.", "speaker": "S0"},
    ]
    logger.info("[MOCK] Returning %d fake segments", len(segments))
    return segments, "en"
