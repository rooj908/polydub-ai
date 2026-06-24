"""
models/video_processor.py  —  CPU-Optimized
FFmpeg-only pipeline. No Demucs (too slow on CPU).
Uses simple FFmpeg audio split instead.
"""
from __future__ import annotations
import logging
import shutil
import subprocess
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)
FFMPEG  = shutil.which("ffmpeg")  or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    logger.debug("CMD: %s", " ".join(cmd))
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"FFmpeg error:\n{r.stderr[-600:]}")
    return r


# ── 1. Extract audio ──────────────────────────────────────────────────────────
def extract_audio(video_path: str, out_path: Optional[str] = None) -> str:
    video_path = str(video_path)
    out_path   = out_path or f"audio/{Path(video_path).stem}_raw.wav"
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    _run([FFMPEG, "-y", "-i", video_path, "-vn",
          "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1", out_path])
    logger.info("Audio extracted → %s", out_path)
    return out_path


# ── 2. Separate background (FFmpeg HPF — CPU-safe) ────────────────────────────
def separate_background(audio_path: str, speech_out=None, bg_out=None):
    stem       = Path(audio_path).stem
    speech_out = speech_out or f"audio/{stem}_speech.wav"
    bg_out     = bg_out     or f"audio/{stem}_bg.wav"

    # Highpass → isolates voice; Lowpass → background rumble + music
    _run([FFMPEG, "-y", "-i", audio_path,
          "-af", "highpass=f=150,lowpass=f=8000",
          "-ar", "22050", "-ac", "1", speech_out])
    _run([FFMPEG, "-y", "-i", audio_path,
          "-af", "lowpass=f=400,volume=0.5",
          "-ar", "22050", "-ac", "1", bg_out])

    logger.info("Audio split → speech=%s, bg=%s", speech_out, bg_out)
    return speech_out, bg_out


# ── 3. Generate SRT ───────────────────────────────────────────────────────────
def _ts(s: float) -> str:
    h, r = divmod(int(s), 3600); m, sec = divmod(r, 60)
    ms = int((s - int(s)) * 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def generate_srt(segments: list[dict], lang: str, path: str) -> str:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for i, seg in enumerate(segments, 1):
        lines.append(f"{i}\n{_ts(seg.get('start',0))} --> {_ts(seg.get('end',0))}\n{seg.get('text','').strip()}\n")
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    logger.info("SRT → %s (%d entries)", path, len(segments))
    return path


# ── 4. Mix dubbed speech + background ────────────────────────────────────────
def mix_dubbed_audio(speech_path: str, bg_path: str, out_path: str,
                     speech_vol: float = 1.0, bg_vol: float = 0.20) -> str:
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)

    if not Path(bg_path).exists():
        shutil.copy(speech_path, out_path)
        return out_path

    fg = f"[0:a]volume={speech_vol}[a0]"
    bg = f"[1:a]volume={bg_vol}[a1]"
    mx = "[a0][a1]amix=inputs=2:duration=first:dropout_transition=2[out]"
    _run([FFMPEG, "-y",
          "-i", speech_path, "-i", bg_path,
          "-filter_complex", f"{fg};{bg};{mx}",
          "-map", "[out]", "-ar", "44100", out_path])
    logger.info("Mixed audio → %s", out_path)
    return out_path


# ── 5. Assemble final video ───────────────────────────────────────────────────
def assemble_video(video_path: str, audio_path: str, out_path: str, quality: str = "medium") -> str:
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    _run([FFMPEG, "-y",
          "-i", video_path, "-i", audio_path,
          "-c:v", "copy",           # no re-encode = fast on CPU
          "-c:a", "aac", "-b:a", "192k",
          "-map", "0:v:0", "-map", "1:a:0",
          "-shortest", out_path])
    logger.info("Dubbed video → %s", out_path)
    return out_path
