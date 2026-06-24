# 🎬 PolyDub AI — CPU Edition

Multilingual video dubbing — optimized for machines **without a GPU**.

---

## ⚡ CPU Stack

| Component | Library | Why CPU-friendly |
|---|---|---|
| Transcription | `faster-whisper` tiny | 4× faster than Whisper, uses int8 quantization |
| Translation | `deep-translator` (Google) | Online API — zero local compute |
| TTS | `gTTS` (Google) | Online API — zero local compute |
| Video | `FFmpeg` | Native binary — always fast |
| Diarization | Energy heuristic | No ML model needed |

---

## 🗂 Project Structure

```
polydub_ai/
├── app.py                    ← Streamlit UI
├── requirements.txt          ← CPU-only deps
├── Dockerfile
├── README.md
├── .env.example
├── .streamlit/config.toml
│
├── models/
│   ├── transcriber.py        ← faster-whisper (tiny, int8, CPU)
│   ├── translator.py         ← Google Translate (deep-translator)
│   ├── tts.py                ← gTTS → WAV concat
│   ├── speaker.py            ← Energy-based heuristic diarization
│   └── video_processor.py   ← FFmpeg extract / mix / assemble
│
├── uploads/   ← source videos go here
├── outputs/   ← dubbed videos come here
├── subtitles/ ← SRT files
└── audio/     ← temp audio files
```

---

## 🚀 Install & Run (CPU)

### Step 1 — FFmpeg install karo

**Windows:**
- https://ffmpeg.org/download.html se download
- `C:\ffmpeg\bin` ko System PATH mein add karo

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Linux:**
```bash
sudo apt install ffmpeg -y
```

---

### Step 2 — Project setup

```bash
cd polydub_ai

# Virtual environment banao
python -m venv venv

# Activate karo
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

---

### Step 3 — Dependencies install

```bash
pip install -r requirements.txt
```

> Sirf ~500 MB download hoga (GPU wale ~4 GB the!)

---

### Step 4 — App chalao

```bash
streamlit run app.py
```

Browser mein khulega: **http://localhost:8501**

---

## ⏱ Expected Processing Times (CPU)

| Video Length | Transcription | Translation | TTS | Total |
|---|---|---|---|---|
| 1 min | ~30s | ~10s | ~20s | ~1 min |
| 5 min | ~2 min | ~30s | ~1 min | ~4 min |
| 10 min | ~4 min | ~1 min | ~2 min | ~7 min |

---

## 🌐 Supported Languages

| Language | TTS | Translation |
|---|---|---|
| 🇺🇸 English | ✅ gTTS | ✅ Google |
| 🇵🇰 Urdu | ✅ gTTS | ✅ Google |
| 🇨🇳 Chinese | ✅ gTTS | ✅ Google |
| 🇰🇷 Korean | ✅ gTTS | ✅ Google |
| 🇹🇭 Thai | ✅ gTTS | ✅ Google |

---

## 🔮 GPU mein upgrade karna ho toh

`requirements.txt` mein replace karo:
```
faster-whisper → openai-whisper (large model)
gTTS → TTS (Coqui XTTS-v2)
# aur HF_TOKEN add karo pyannote ke liye
```

---

## 🐳 Docker

```bash
docker build -t polydub-ai .
docker run -p 8501:8501 polydub-ai
```
