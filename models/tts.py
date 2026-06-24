"""
models/tts.py  —  CPU-Optimized
Uses gTTS (Google Text-to-Speech) — online, lightweight, supports all 5 languages.
No model download. Works perfectly on CPU.
"""
from __future__ import annotations
import logging
import os
import wave
import struct
import math
import shutil
from pathlib import Path

logger = logging.getLogger(__name__)

# gTTS language codes for our 5 supported languages
GTTS_LANG = {
    "en": "en",
    "ur": "ur",
    "zh": "zh-CN",
    "ko": "ko",
    "th": "th",
}


def _gtts_synthesise(text: str, lang: str, out_wav: str) -> bool:
    """Synthesise using gTTS, convert MP3→WAV via pydub."""
    try:
        from gtts import gTTS  # type: ignore
        gtts_lang = GTTS_LANG.get(lang, "en")
        tts = gTTS(text=text, lang=gtts_lang, slow=False)

        mp3_path = out_wav.replace(".wav", ".mp3")
        tts.save(mp3_path)

        # Convert to WAV
        try:
            from pydub import AudioSegment  # type: ignore
            AudioSegment.from_mp3(mp3_path).set_frame_rate(22050).set_channels(1).export(out_wav, format="wav")
            os.remove(mp3_path)
        except Exception:
            shutil.move(mp3_path, out_wav)   # keep as-is if pydub fails

        return Path(out_wav).exists()
    except Exception as exc:
        logger.warning("gTTS failed: %s", exc)
        return False


def _silent_wav(duration: float, out_path: str):
    """Write a short silent WAV as fallback."""
    sr = 22050
    n = int(sr * max(duration, 0.5))
    with wave.open(out_path, "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(struct.pack(f"<{n}h", *[int(200 * math.sin(2*math.pi*220*i/sr)) for i in range(n)]))


def synthesize_speech(segments: list[dict], lang: str, speaker_info: list[dict], out_path: str) -> str:
    """
    Synthesise all segments with gTTS and concatenate into one WAV.
    """
    out_path = str(out_path)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)

    tmp_dir = Path("audio") / "tts_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    seg_files: list[tuple[float, float, str]] = []

    for idx, seg in enumerate(segments):
        text  = seg.get("text", "").strip()
        start = seg.get("start", 0.0)
        end   = seg.get("end",   start + 2.0)
        fpath = str(tmp_dir / f"seg_{idx:04d}_{lang}.wav")

        if text:
            ok = _gtts_synthesise(text, lang, fpath)
            if not ok:
                _silent_wav(end - start, fpath)
        else:
            _silent_wav(end - start, fpath)

        seg_files.append((start, end, fpath))
        logger.debug("TTS seg %d/%d done", idx+1, len(segments))

    _concat_timeline(seg_files, out_path)
    logger.info("Speech synthesised → %s", out_path)
    return out_path


def _concat_timeline(seg_files: list[tuple[float, float, str]], out_path: str, sr: int = 22050):
    """Place each segment at its original timestamp, fill gaps with silence."""
    if not seg_files:
        _silent_wav(1.0, out_path); return

    total_end  = max(e for _, e, _ in seg_files)
    total_samp = int(total_end * sr) + sr
    buf = bytearray(total_samp * 2)

    for start, end, fpath in seg_files:
        if not Path(fpath).exists():
            continue
        try:
            with wave.open(fpath, "r") as wf:
                file_sr  = wf.getframerate()
                raw      = wf.readframes(wf.getnframes())
        except Exception:
            continue

        # Crude resample if needed
        if file_sr != sr:
            samples = [struct.unpack("<h", raw[i*2:i*2+2])[0] for i in range(len(raw)//2)]
            ratio   = sr / file_sr
            samples = [samples[int(j/ratio)] for j in range(int(len(samples)*ratio))]
            raw     = struct.pack(f"<{len(samples)}h", *samples)

        off = int(start * sr) * 2
        end_b = off + len(raw)
        if end_b <= len(buf):
            buf[off:end_b] = raw
        elif off < len(buf):
            buf[off:] = raw[:len(buf)-off]

    with wave.open(out_path, "w") as out_wf:
        out_wf.setnchannels(1); out_wf.setsampwidth(2); out_wf.setframerate(sr)
        out_wf.writeframes(bytes(buf))
