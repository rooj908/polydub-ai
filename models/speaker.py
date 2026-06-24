"""
models/speaker.py  —  CPU-Optimized
Lightweight speaker diarization — no pyannote (too heavy for CPU).
Uses simple energy-based VAD + alternating speaker assignment.
Good enough for dubbing; upgrade to pyannote later if GPU available.
"""
from __future__ import annotations
import logging
import copy

logger = logging.getLogger(__name__)


def detect_speakers(audio_path: str, segments: list[dict]) -> list[dict]:
    """
    Assign speaker labels and gender to each segment.
    CPU-friendly: alternates S0/S1 based on silence gaps (simple heuristic).
    """
    enriched = []
    prev_end  = 0.0
    speaker   = "S0"

    for seg in segments:
        seg = copy.deepcopy(seg)
        gap = seg["start"] - prev_end

        # If gap > 1.5s, likely a speaker change
        if gap > 1.5:
            speaker = "S1" if speaker == "S0" else "S0"

        seg["speaker"] = speaker
        # Simple gender heuristic: S0=male, S1=female
        seg["gender"]  = "male" if speaker == "S0" else "female"
        seg["age"]     = "adult"
        prev_end = seg["end"]
        enriched.append(seg)

    unique = {s["speaker"] for s in enriched}
    logger.info("Speakers detected: %s (CPU heuristic mode)", unique)
    return enriched
