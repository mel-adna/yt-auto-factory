# YouTube Auto Factory 🏭

A fully automated **"Text-to-Video" Pipeline** that generates viral, faceless YouTube Shorts using local AI and free APIs.

> **Status:** ✅ Fully Operational
> **Quality:** 1080x1920 (Vertical), 30fps

---

## 🧠 How It Works (The Architecture)

The system works in **4 Phases**, powered by separate engines located in the `app/` folder:

### 1. **Content Engine** (`app/content_engine.py`)
-   **Brain**: Uses **Google Gemini 2.0 Flash** (Free Tier) to understand the topic.
-   **Output**: Generates a viral script, a list of visual keywords for stock footage, and YouTube metadata (Title/Description/Hashtags).
-   *Resilience:* If `2.0-Flash` is unavailable, it automatically falls back to `flash-latest`.

### 2. **Voice Engine** (`app/voice_engine.py`)
-   **Voice**: Uses **Edge-TTS** (Microsoft Edge's Neural Text-to-Speech) to generate a high-quality "Deep American Male" voiceover.
-   **Offline**: Runs locally without requiring an API key for voice generation.

### 3. **Visual Engine** (`app/visual_engine.py`)
-   **Eyes**: Connects to the **Pexels API** to search for free stock videos.
-   **Logic**: It takes the "visual_keywords" from Phase 1, searches for **Vertical (Portrait)** videos, and downloads 4-5 unique clips to `assets/`.

### 4. **Editor Engine** (`app/editor_engine.py`)
-   **The Magic**: This is where everything comes together using **MoviePy** and **OpenAI Whisper**.
-   **Video**: Stitches the Pexels clips together to match the audio length.
-   **Subtitles**: Uses **Whisper (AI)** to transcribe the audio and generate **word-level timestamps**.
-   **Style**: Burns in "Hormozi-style" subtitles (White text, All-Caps, Thick Black Outline).
-   **Audio Mix**: Mixes the Voiceover with a looping **Background Ambience** (`assets/background.ogg`) at 10% volume.

---

## � Features
-   **Zero Cost**: Uses only free tiers (Gemini, Pexels) and open-source local libs.
-   **Background Music**: Includes persistent "Rain & Thunder" ambience.
-   **Viral Aesthetic**: Subtitles designed for high retention.
-   **Robust**: Handles API errors and system incompatibilities automatically.

---

## 🛠️ Installation Guide

### 1. System Requirements (Linux)
You need `ffmpeg` and `imagemagick` installed for video processing.
```bash
sudo apt update && sudo apt install ffmpeg imagemagick -y
```

### 2. Fix ImageMagick Security Policy
Linux often blocks text generation by default. Run this command to fix it:
```bash
sudo sed -i 's/rights="none" pattern="@\*"/rights="read|write" pattern="@*"/g' /etc/ImageMagick-6/policy.xml
```

### 3. Python Setup
Clone the repo and install dependencies:
```bash
# Create Virtual Environment
python3 -m venv venv
source venv/bin/activate

# Install Libraries
pip install -r requirements.txt
```

### 4. API Keys
Create a `.env` file with your keys:
```bash
# Get free key from https://aistudio.google.com/app/apikey
GEMINI_API_KEY=your_key_here

# Get free key from https://www.pexels.com/api/
PEXELS_API_KEY=your_key_here
```

---

## 🎬 Usage

**Run the generator:**
```bash
python main.py
```
*Default Topic: "Stoic Psychology Facts"*

**Run with a custom topic:**
```bash
python main.py --topic "Scary Ghost Stories"
```
```bash
python main.py --topic "Space Facts that will blow your mind"
```

The final video will be saved in the `output/` folder.

---

## 📂 Project Structure
```
yt_auto_factory/
├── app/
│   ├── content_engine.py   # Gemini AI
│   ├── voice_engine.py     # Edge TTS
│   ├── visual_engine.py    # Pexels Downloader
│   └── editor_engine.py    # MoviePy + Whisper
├── assets/                 # Temp storage (video/audio)
│   └── background.ogg      # Ambient background music
├── output/                 # Final Videos go here
├── main.py                 # The Commander
├── requirements.txt
└── .env
```
