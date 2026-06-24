"""
PolyDub AI — Multilingual Video Dubbing Application
Main Streamlit entry point
"""

import streamlit as st
import os
import time
import json
from pathlib import Path
import tempfile
import shutil

# ── Page config (must be first Streamlit call) ──────────────────────────────
st.set_page_config(
    page_title="PolyDub AI",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject custom CSS ────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* ── Google Fonts ── */
  @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

  /* ── Root palette ── */
  :root {
    --bg:        #0B0D11;
    --surface:   #12151C;
    --surface2:  #1A1F2B;
    --border:    #252B38;
    --accent:    #6C63FF;
    --accent2:   #FF6B9D;
    --success:   #22D3A5;
    --warn:      #F59E0B;
    --text:      #E8ECF4;
    --muted:     #6B7280;
    --font:      'Space Grotesk', sans-serif;
    --mono:      'JetBrains Mono', monospace;
  }

  /* ── Global resets ── */
  html, body, [class*="css"] {
    font-family: var(--font) !important;
    background-color: var(--bg) !important;
    color: var(--text) !important;
  }

  /* ── Hide Streamlit chrome ── */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding: 1.5rem 2rem 4rem !important; max-width: 1280px !important; }

  /* ── Sidebar ── */
  section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
  }
  section[data-testid="stSidebar"] .stMarkdown h1,
  section[data-testid="stSidebar"] .stMarkdown h2,
  section[data-testid="stSidebar"] .stMarkdown h3 { color: var(--text) !important; }

  /* ── Hero header ── */
  .hero {
    background: linear-gradient(135deg, #12151C 0%, #1a1233 50%, #12151C 100%);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
  }
  .hero::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 240px; height: 240px;
    background: radial-gradient(circle, rgba(108,99,255,0.18) 0%, transparent 70%);
    pointer-events: none;
  }
  .hero-title {
    font-size: 2.6rem;
    font-weight: 700;
    background: linear-gradient(90deg, #6C63FF, #FF6B9D);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 0.4rem 0;
    line-height: 1.15;
  }
  .hero-sub {
    color: var(--muted);
    font-size: 1rem;
    margin: 0;
    font-weight: 400;
  }

  /* ── Cards ── */
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.25rem;
  }
  .card-title {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin: 0 0 0.75rem 0;
  }

  /* ── Step badges ── */
  .step-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: rgba(108,99,255,0.12);
    border: 1px solid rgba(108,99,255,0.3);
    border-radius: 6px;
    padding: 0.25rem 0.65rem;
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--accent);
    margin-bottom: 0.6rem;
  }

  /* ── Lang pills ── */
  .lang-pill {
    display: inline-block;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 0.3rem 0.85rem;
    font-size: 0.8rem;
    font-weight: 500;
    margin: 0.2rem;
    cursor: pointer;
    transition: all 0.15s;
  }
  .lang-pill.active {
    background: rgba(108,99,255,0.15);
    border-color: var(--accent);
    color: var(--accent);
  }

  /* ── Log box ── */
  .log-box {
    background: #080A0E;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem 1.25rem;
    font-family: var(--mono);
    font-size: 0.78rem;
    line-height: 1.7;
    max-height: 280px;
    overflow-y: auto;
    color: #9CA3AF;
  }
  .log-ok   { color: var(--success); }
  .log-warn { color: var(--warn); }
  .log-err  { color: #F87171; }
  .log-info { color: #60A5FA; }

  /* ── Status chips ── */
  .chip {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    border-radius: 20px;
    padding: 0.25rem 0.75rem;
    font-size: 0.75rem;
    font-weight: 600;
  }
  .chip-idle    { background: var(--surface2); color: var(--muted); border: 1px solid var(--border); }
  .chip-running { background: rgba(108,99,255,0.15); color: var(--accent); border: 1px solid rgba(108,99,255,0.4); }
  .chip-done    { background: rgba(34,211,165,0.12); color: var(--success); border: 1px solid rgba(34,211,165,0.35); }
  .chip-error   { background: rgba(248,113,113,0.12); color: #F87171; border: 1px solid rgba(248,113,113,0.35); }

  /* ── Streamlit widget overrides ── */
  .stButton > button {
    background: linear-gradient(135deg, var(--accent), #8B5CF6) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: var(--font) !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    padding: 0.55rem 1.5rem !important;
    transition: opacity 0.15s !important;
  }
  .stButton > button:hover { opacity: 0.88 !important; }
  .stButton > button:disabled { opacity: 0.4 !important; }

  div[data-testid="stFileUploadDropzone"] {
    background: var(--surface2) !important;
    border: 2px dashed var(--border) !important;
    border-radius: 12px !important;
    color: var(--muted) !important;
  }

  .stSelectbox > div > div,
  .stMultiSelect > div > div {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
  }

  .stProgress > div > div > div {
    background: linear-gradient(90deg, var(--accent), var(--accent2)) !important;
  }

  div[data-testid="metric-container"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 1rem 1.2rem !important;
  }
  div[data-testid="metric-container"] label { color: var(--muted) !important; }

  .stTabs [data-baseweb="tab-list"] { background: transparent !important; gap: 0.25rem; }
  .stTabs [data-baseweb="tab"] {
    background: var(--surface2) !important;
    border-radius: 8px 8px 0 0 !important;
    color: var(--muted) !important;
    font-family: var(--font) !important;
  }
  .stTabs [aria-selected="true"] {
    background: var(--surface) !important;
    color: var(--text) !important;
    border-bottom: 2px solid var(--accent) !important;
  }

  /* ── Download button ── */
  .dl-btn {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 0.5rem 1rem;
    color: var(--text);
    font-family: var(--font);
    font-size: 0.85rem;
    font-weight: 500;
    cursor: pointer;
    text-decoration: none;
    transition: border-color 0.15s;
    margin: 0.25rem;
  }
  .dl-btn:hover { border-color: var(--accent); color: var(--accent); }

  /* ── Divider ── */
  hr { border-color: var(--border) !important; margin: 1.5rem 0 !important; }

  /* ── Info alert ── */
  .info-alert {
    background: rgba(108,99,255,0.08);
    border-left: 3px solid var(--accent);
    border-radius: 0 8px 8px 0;
    padding: 0.75rem 1rem;
    font-size: 0.85rem;
    color: var(--muted);
    margin-bottom: 1rem;
  }
</style>
""", unsafe_allow_html=True)

# ── Directory bootstrap ───────────────────────────────────────────────────────
for d in ["uploads", "outputs", "subtitles", "audio"]:
    Path(d).mkdir(exist_ok=True)

# ── Session-state defaults ────────────────────────────────────────────────────
defaults = {
    "logs": [],
    "stage": "idle",        # idle | processing | done | error
    "progress": 0,
    "result": None,         # dict with paths when done
    "transcript": None,
    "detected_lang": None,
    "processing": False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Language registry ─────────────────────────────────────────────────────────
LANGUAGES = {
    "English": {"code": "en", "flag": "🇺🇸", "whisper": "en"},
    "Urdu":    {"code": "ur", "flag": "🇵🇰", "whisper": "ur"},
    "Chinese": {"code": "zh", "flag": "🇨🇳", "whisper": "zh"},
    "Korean":  {"code": "ko", "flag": "🇰🇷", "whisper": "ko"},
    "Thai":    {"code": "th", "flag": "🇹🇭", "whisper": "th"},
}

# ── Helper: add log entry ─────────────────────────────────────────────────────
def log(msg: str, level: str = "info"):
    ts = time.strftime("%H:%M:%S")
    st.session_state.logs.append({"ts": ts, "msg": msg, "level": level})

def render_logs():
    if not st.session_state.logs:
        st.markdown('<div class="log-box"><span class="log-info">Waiting for input…</span></div>',
                    unsafe_allow_html=True)
        return
    lines = []
    for entry in st.session_state.logs[-60:]:  # last 60 lines
        cls = f"log-{entry['level']}"
        icon = {"info": "▸", "ok": "✔", "warn": "⚠", "err": "✖"}.get(entry["level"], "▸")
        lines.append(f'<span class="log-info">[{entry["ts"]}]</span> '
                     f'<span class="{cls}">{icon} {entry["msg"]}</span>')
    html = '<div class="log-box">' + "<br>".join(lines) + "</div>"
    st.markdown(html, unsafe_allow_html=True)

# ── Pipeline runner ───────────────────────────────────────────────────────────
def run_pipeline(video_path: str, target_langs: list[str], progress_bar, status_text):
    """Orchestrates the full dubbing pipeline."""
    from models.transcriber import transcribe_audio
    from models.speaker import detect_speakers
    from models.translator import translate_segments
    from models.tts import synthesize_speech
    from models.video_processor import (
        extract_audio, separate_background, mix_dubbed_audio,
        generate_srt, assemble_video
    )

    results = {}
    total_steps = 6 + len(target_langs) * 2
    step = 0

    def advance(msg, level="info"):
        nonlocal step
        step += 1
        pct = int((step / total_steps) * 100)
        st.session_state.progress = pct
        progress_bar.progress(pct / 100)
        status_text.markdown(f'<span class="chip chip-running">⚙ {msg}</span>',
                             unsafe_allow_html=True)
        log(msg, level)

    try:
        # ── Step 1: Extract audio ────────────────────────────────────────────
        advance("Extracting audio from video…")
        audio_path = extract_audio(video_path)
        log(f"Audio saved → {audio_path}", "ok")

        # ── Step 2: Separate background ──────────────────────────────────────
        advance("Separating speech from background audio…")
        speech_path, bg_path = separate_background(audio_path)
        log(f"Speech track → {speech_path}", "ok")

        # ── Step 3: Transcribe ───────────────────────────────────────────────
        advance("Transcribing speech with Whisper…")
        transcript, detected_lang = transcribe_audio(speech_path)
        st.session_state.transcript = transcript
        st.session_state.detected_lang = detected_lang
        lang_name = next((k for k, v in LANGUAGES.items()
                          if v["code"] == detected_lang), detected_lang)
        log(f"Detected language: {lang_name} ({detected_lang})", "ok")
        log(f"Transcribed {len(transcript)} segment(s)", "ok")

        # ── Step 4: Speaker diarization ──────────────────────────────────────
        advance("Detecting speakers…")
        segments_with_speakers = detect_speakers(speech_path, transcript)
        speaker_count = len({s.get("speaker", "S0") for s in segments_with_speakers})
        log(f"Found {speaker_count} speaker(s)", "ok")

        # ── Step 5: Generate original-language SRT ───────────────────────────
        advance("Generating source-language subtitles…")
        src_srt = generate_srt(transcript, detected_lang,
                               path=f"subtitles/source_{detected_lang}.srt")
        results["source_srt"] = src_srt
        log(f"SRT saved → {src_srt}", "ok")

        # ── Per-language steps ───────────────────────────────────────────────
        results["dubbed_videos"] = {}
        results["translated_srts"] = {}

        for lang_name in target_langs:
            lang_info = LANGUAGES[lang_name]
            lang_code = lang_info["code"]

            if lang_code == detected_lang:
                log(f"Skipping {lang_name} (same as source)", "warn")
                continue

            # Translate
            advance(f"Translating to {lang_name}…")
            translated = translate_segments(segments_with_speakers,
                                           src_lang=detected_lang,
                                           tgt_lang=lang_code)
            log(f"Translation to {lang_name} complete ({len(translated)} segments)", "ok")

            # SRT
            tgt_srt = generate_srt(translated, lang_code,
                                   path=f"subtitles/dubbed_{lang_code}.srt")
            results["translated_srts"][lang_name] = tgt_srt

            # TTS
            advance(f"Synthesizing {lang_name} voice…")
            dubbed_speech = synthesize_speech(translated, lang_code,
                                              segments_with_speakers,
                                              out_path=f"audio/tts_{lang_code}.wav")
            log(f"TTS audio → {dubbed_speech}", "ok")

            # Mix + assemble
            mixed_audio = mix_dubbed_audio(dubbed_speech, bg_path,
                                           out_path=f"audio/mixed_{lang_code}.wav")
            dubbed_video = assemble_video(video_path, mixed_audio,
                                          out_path=f"outputs/dubbed_{lang_code}.mp4")
            results["dubbed_videos"][lang_name] = dubbed_video
            log(f"Dubbed video saved → {dubbed_video}", "ok")

        # ── Done ─────────────────────────────────────────────────────────────
        st.session_state.result = results
        st.session_state.stage = "done"
        st.session_state.progress = 100
        progress_bar.progress(1.0)
        status_text.markdown('<span class="chip chip-done">✔ Processing complete</span>',
                             unsafe_allow_html=True)
        log("Pipeline finished successfully.", "ok")

    except Exception as exc:
        st.session_state.stage = "error"
        log(f"Pipeline error: {exc}", "err")
        status_text.markdown('<span class="chip chip-error">✖ Error occurred</span>',
                             unsafe_allow_html=True)
        raise


# ════════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ════════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="padding: 0.5rem 0 1.5rem 0;">
      <div style="font-size:1.5rem; font-weight:700; background:linear-gradient(90deg,#6C63FF,#FF6B9D);
                  -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;">
        🎬 PolyDub AI
      </div>
      <div style="font-size:0.75rem; color:#6B7280; margin-top:0.2rem;">v1.0 · Multilingual Dubbing</div>
    </div>
    """, unsafe_allow_html=True)

    # CPU Mode Banner
    st.markdown("""
    <div style="background:rgba(245,158,11,0.1); border:1px solid rgba(245,158,11,0.4);
                border-radius:8px; padding:0.6rem 0.8rem; margin-bottom:1rem; font-size:0.78rem;">
      <span style="color:#F59E0B; font-weight:700;">⚡ CPU Mode Active</span><br>
      <span style="color:#6B7280;">faster-whisper tiny + gTTS + Google Translate</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### ⚙️ Settings")

    quality = st.selectbox("Output Quality", ["Medium (480p)", "Original"],
                           help="Resolution of the output dubbed video")
    keep_bg = st.checkbox("Keep background audio", value=True,
                           help="Preserve music and ambient sounds in dubbed video")

    st.markdown("---")
    st.markdown("### 📖 How it works")
    steps_html = """
    <div style="font-size:0.8rem; color:#6B7280; line-height:2;">
      <div>① Upload video (MP4 / MOV / AVI)</div>
      <div>② Select target language(s)</div>
      <div>③ Click <b style='color:#E8ECF4'>Start Dubbing</b></div>
      <div>④ Download dubbed video + SRT</div>
    </div>
    """
    st.markdown(steps_html, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 🌐 Supported Languages")
    for name, info in LANGUAGES.items():
        st.markdown(f"{info['flag']} {name} `{info['code']}`")

    st.markdown("---")
    if st.button("🗑 Reset Session", use_container_width=True):
        for k, v in defaults.items():
            st.session_state[k] = v
        st.rerun()


# ════════════════════════════════════════════════════════════════════════════════
#  MAIN CONTENT
# ════════════════════════════════════════════════════════════════════════════════

# ── Hero ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <p class="hero-title">PolyDub AI</p>
  <p class="hero-sub">Upload a video · Choose languages · Get a dubbed, subtitled version in seconds</p>
</div>
""", unsafe_allow_html=True)

# ── Tabs ─────────────────────────────────────────────────────────────────────
tab_upload, tab_transcript, tab_results = st.tabs(
    ["📤 Upload & Configure", "📝 Transcript", "🎬 Results & Download"])

# ════════════════════ TAB 1 – UPLOAD ═════════════════════════════════════════
with tab_upload:
    col_left, col_right = st.columns([1.1, 0.9], gap="large")

    with col_left:
        st.markdown('<div class="step-badge">Step 1 — Upload</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Video File</div>', unsafe_allow_html=True)

        uploaded = st.file_uploader(
            "Drop your video here",
            type=["mp4", "mov", "avi"],
            label_visibility="collapsed",
        )

        if uploaded:
            # Save to disk
            save_path = Path("uploads") / uploaded.name
            with open(save_path, "wb") as f:
                f.write(uploaded.getbuffer())

            file_mb = uploaded.size / (1024 * 1024)
            st.markdown(f"""
            <div class="card" style="margin-top:0.75rem;">
              <div class="card-title">File Info</div>
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.5rem; font-size:0.85rem;">
                <div><span style="color:#6B7280">Name</span><br>{uploaded.name}</div>
                <div><span style="color:#6B7280">Size</span><br>{file_mb:.1f} MB</div>
                <div><span style="color:#6B7280">Type</span><br>{uploaded.type}</div>
                <div><span style="color:#6B7280">Status</span><br><span style="color:#22D3A5">✔ Ready</span></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            st.video(str(save_path))

    with col_right:
        st.markdown('<div class="step-badge">Step 2 — Configure</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Target Languages</div>', unsafe_allow_html=True)

        st.markdown('<div class="info-alert">Select one or more languages to dub your video into. The source language is auto-detected.</div>',
                    unsafe_allow_html=True)

        selected_langs = st.multiselect(
            "Target Languages",
            options=list(LANGUAGES.keys()),
            default=["Urdu"],
            format_func=lambda x: f"{LANGUAGES[x]['flag']} {x}",
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown('<div class="step-badge">Step 3 — Process</div>', unsafe_allow_html=True)

        ready = uploaded is not None and len(selected_langs) > 0
        if not ready:
            st.markdown('<div class="info-alert">Upload a video and choose at least one language to continue.</div>',
                        unsafe_allow_html=True)

        start_btn = st.button(
            "🚀 Start Dubbing",
            disabled=not ready or st.session_state.processing,
            use_container_width=True,
        )

        # Progress section
        st.markdown("---")
        st.markdown('<div class="card-title">Pipeline Status</div>', unsafe_allow_html=True)

        progress_bar = st.progress(st.session_state.progress / 100)
        status_text = st.empty()

        if st.session_state.stage == "idle":
            status_text.markdown('<span class="chip chip-idle">○ Idle</span>', unsafe_allow_html=True)
        elif st.session_state.stage == "done":
            status_text.markdown('<span class="chip chip-done">✔ Complete</span>', unsafe_allow_html=True)
        elif st.session_state.stage == "error":
            status_text.markdown('<span class="chip chip-error">✖ Error</span>', unsafe_allow_html=True)

        st.markdown('<div class="card-title" style="margin-top:1rem;">Processing Logs</div>', unsafe_allow_html=True)
        render_logs()

    # ── Trigger pipeline ─────────────────────────────────────────────────────
    if start_btn and ready:
        st.session_state.processing = True
        st.session_state.stage = "processing"
        st.session_state.logs = []
        st.session_state.progress = 0
        st.session_state.result = None

        video_path = str(Path("uploads") / uploaded.name)
        log(f"Starting pipeline for: {uploaded.name}", "info")
        log(f"Target languages: {', '.join(selected_langs)}", "info")

        try:
            run_pipeline(video_path, selected_langs, progress_bar, status_text)
        except Exception as e:
            log(str(e), "err")
        finally:
            st.session_state.processing = False
            st.rerun()


# ════════════════════ TAB 2 – TRANSCRIPT ══════════════════════════════════════
with tab_transcript:
    if st.session_state.transcript is None:
        st.markdown("""
        <div style="text-align:center; padding:4rem 0; color:#6B7280;">
          <div style="font-size:2.5rem; margin-bottom:0.75rem;">📝</div>
          <div style="font-weight:600; margin-bottom:0.4rem;">No transcript yet</div>
          <div style="font-size:0.85rem;">Upload and process a video to see the transcript here.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        transcript = st.session_state.transcript
        detected = st.session_state.detected_lang

        col1, col2, col3 = st.columns(3)
        col1.metric("Segments", len(transcript))
        col2.metric("Detected Language", detected.upper() if detected else "—")
        total_dur = max((s.get("end", 0) for s in transcript), default=0)
        col3.metric("Duration", f"{total_dur:.1f}s")

        st.markdown("---")
        st.markdown('<div class="card-title">Transcript Segments</div>', unsafe_allow_html=True)

        for i, seg in enumerate(transcript):
            start = seg.get("start", 0)
            end = seg.get("end", 0)
            text = seg.get("text", "").strip()
            speaker = seg.get("speaker", "S0")
            with st.expander(f"[{start:.2f}s → {end:.2f}s] {speaker} — {text[:60]}…" if len(text) > 60 else f"[{start:.2f}s → {end:.2f}s] {speaker}"):
                st.write(text)
                if "translation" in seg:
                    for lang, ttext in seg["translation"].items():
                        st.write(f"**{lang}:** {ttext}")


# ════════════════════ TAB 3 – RESULTS ════════════════════════════════════════
with tab_results:
    if st.session_state.result is None or st.session_state.stage != "done":
        st.markdown("""
        <div style="text-align:center; padding:4rem 0; color:#6B7280;">
          <div style="font-size:2.5rem; margin-bottom:0.75rem;">🎬</div>
          <div style="font-weight:600; margin-bottom:0.4rem;">No results yet</div>
          <div style="font-size:0.85rem;">Process a video to see dubbed outputs here.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        result = st.session_state.result
        dubbed_videos = result.get("dubbed_videos", {})
        translated_srts = result.get("translated_srts", {})
        source_srt = result.get("source_srt")

        st.markdown(f"""
        <div class="card">
          <div class="card-title">Processing Summary</div>
          <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:1rem; font-size:0.85rem;">
            <div><span style="color:#6B7280">Dubbed Videos</span><br>
                 <strong style="color:#22D3A5">{len(dubbed_videos)}</strong></div>
            <div><span style="color:#6B7280">Subtitle Files</span><br>
                 <strong style="color:#22D3A5">{len(translated_srts) + (1 if source_srt else 0)}</strong></div>
            <div><span style="color:#6B7280">Status</span><br>
                 <strong style="color:#22D3A5">✔ Complete</strong></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Source subtitles
        if source_srt and Path(source_srt).exists():
            st.markdown('<div class="card-title">Source Subtitles</div>', unsafe_allow_html=True)
            with open(source_srt, "rb") as f:
                st.download_button("⬇ Download Source SRT", f, file_name=Path(source_srt).name,
                                   mime="text/plain")

        st.markdown("---")

        if dubbed_videos:
            st.markdown('<div class="card-title">Dubbed Videos</div>', unsafe_allow_html=True)
            for lang_name, video_path in dubbed_videos.items():
                info = LANGUAGES.get(lang_name, {})
                flag = info.get("flag", "🌐")
                st.markdown(f"#### {flag} {lang_name}")
                if Path(video_path).exists():
                    st.video(video_path)
                    col_a, col_b = st.columns(2)
                    with col_a:
                        with open(video_path, "rb") as vf:
                            st.download_button(
                                f"⬇ Download {lang_name} Video",
                                vf,
                                file_name=Path(video_path).name,
                                mime="video/mp4",
                            )
                    with col_b:
                        srt_path = translated_srts.get(lang_name)
                        if srt_path and Path(srt_path).exists():
                            with open(srt_path, "rb") as sf:
                                st.download_button(
                                    f"⬇ Download {lang_name} SRT",
                                    sf,
                                    file_name=Path(srt_path).name,
                                    mime="text/plain",
                                )
                else:
                    st.warning(f"Video file not found: {video_path}")
                st.markdown("---")
        else:
            st.info("No dubbed videos were generated. Check the logs for details.")
