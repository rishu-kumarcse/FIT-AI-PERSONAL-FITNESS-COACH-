# FIT-AI-PERSONAL-FITNESS-COACH

<p align="center">
  <strong>Real-Time AI Pose Coaching · Interactive Form Academy · Food &amp; Supplement Chatbot</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-2563EB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Streamlit-1.54.0-38BDF8?style=for-the-badge&logo=streamlit&logoColor=050A14" alt="Streamlit">
  <img src="https://img.shields.io/badge/MediaPipe-0.10.21-818CF8?style=for-the-badge" alt="MediaPipe">
  <img src="https://img.shields.io/badge/OpenCV-4.10-0EA5E9?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV">
  <img src="https://img.shields.io/badge/Groq-AI%20Coach-1D4ED8?style=for-the-badge" alt="Groq AI">
  <img src="https://img.shields.io/badge/SQLite-Session%20Log-0F172A?style=for-the-badge&logo=sqlite&logoColor=38BDF8" alt="SQLite">
</p>

---

## Table of Contents

1. [About the Project](#about-the-project)
2. [Key Features](#key-features)
3. [Supported Exercises & Live Metrics](#supported-exercises--live-metrics)
4. [Design & UI System](#design--ui-system)
5. [System Architecture](#system-architecture)
6. [Technology Stack](#technology-stack)
7. [Project Structure](#project-structure)
8. [Installation & Usage](#installation--usage)
9. [Optional: Groq AI Setup](#optional-groq-ai-setup)
10. [Troubleshooting](#troubleshooting)
11. [Future Scope](#future-scope)
12. [Disclaimer](#disclaimer)

---

## About the Project

**FIT-AI-PERSONAL-FITNESS-COACH** is an AI-powered fitness web application built with **Streamlit**, **MediaPipe Pose Landmarker**, **OpenCV**, **WebRTC**, **Groq**, **gTTS**, and **SQLite**.

It combines four unified experiences inside a modern **Obsidian Charcoal & Coral** telemetry interface:

- **Live Coach** — Webcam-based real-time pose tracking for 8 Strength & Cardio exercises, automatic rep & set counting, AR skeleton overlays, form-status feedback, optional AI voice cues, and workout history logging.
- **Yoga Studio** — Dedicated mindfulness section for 4 live-tracked Yoga asanas (`Tree Pose`, `Warrior II`, `Downward Dog`, `Cobra Pose`) with aligned-hold timer, Asana Library (Sanskrit names + 4-phase SVG posture guides), and separate Yoga Practice Log.
- **Learn Exercises (Form Academy)** — Interactive biomechanical guides for all 8 Strength & Cardio exercises with 4-phase SVG posture diagrams, step-by-step execution, camera setup tips, breathing cues, and common mistakes with fixes.
- **Food & Supplements AI** — Personalized nutrition & supplement chatbot with a live daily macro/hydration calculator (`Calories`, `Protein`, `Carbs`, `Fats`, `Water`), working both **live via Groq LLM** and **offline via a built-in smart local engine**.

---

## Key Features

| Feature | Description |
| :--- | :--- |
| **Athlete Check-In Portal** | Simple offline User ID + **4-digit PIN** login, **Register**, and **Forgot PIN** reset (PBKDF2-salted SQLite storage) |
| **Live WebRTC Camera Feed** | Low-latency browser webcam streaming powered by `streamlit-webrtc` |
| **33-Point AI Pose Detection** | Real-time body landmark tracking using MediaPipe's `pose_landmarker_full.task` |
| **Automatic Rep & Set Tracking** | Counts total reps, current set reps, completed sets, and saves finished sets to SQLite |
| **On-Video AR Telemetry HUD** | Glowing coral skeleton overlay, amber/ivory joint nodes, corner reticles, and color-coded status banners |
| **Live Form Telemetry Panel** | Real-time rep counter, progress bar, joint angle gauge bars, and form status badges |
| **Proactive AI Voice Coach** | Optional Groq LLM cues spoken aloud via `gTTS` on workout start, form issues, set completion, and finish |
| **Exercise Academy** | Visual guides for all 5 exercises with SVG movement phases, tempo, warm-ups, progressions, and one-click `Train →` launch |
| **Nutrition & Supplement Chatbot** | Interactive macro calculator + chat supporting `Non-Vegetarian`, `Vegetarian`, `Eggetarian`, and `Vegan` profiles |
| **Session Log & KPIs** | Persistent SQLite workout history displaying Total Reps, Total Sets, Active Time, Training Days, and daily breakdown table |

---

## Supported Exercises & Yoga Asanas (12 Live Tracked)

### Strength & Cardio (8)

| Exercise | Real-Time Metrics Tracked | Primary Form Checks |
| :--- | :--- | :--- |
| **Squats** | Knee Angle · Back Angle · Depth Status | Depth (`GOOD DEPTH` / `TOO HIGH` / `STANDING`) & forward lean |
| **Push-ups** | Elbow Angle · Body Alignment · Hip Position | Alignment (`Straight` / `Slight Bend` / `Poor Form`) & hip sag/pike |
| **Biceps Curls (Dumbbell)** | Elbow Angle · Shoulder Stability · Swing Detection | Elbow drift (`STABLE` / `ELBOW DRIFTING`) & torso swing |
| **Shoulder Press** | Elbow Angle · Arm Extension · Back Arch | Overhead lockout & lower-back arch (`Neutral` / `Slight Arch` / `Excessive Arch`) |
| **Lunges** | Front Knee Angle · Torso Angle · Balance Status | Knee geometry & balance (`BALANCED` / `OFF BALANCE`) |
| **Jumping Jacks** | Arm Angle · Leg Spread · Jack Status | Full overhead arm sweep & wide foot hop rhythm |
| **High Knees** | Knee Drive Angle · Torso Tilt · Knee Status | Alternating knee drive to hip height & upright posture |
| **Plank Hold** | Aligned Hold (s) · Body Line Angle · Plank Status | Isometric straight-line hold timer & hip sag/pike alerts |

### Yoga Asanas (4 — Alignment & Hold Timer)

| Yoga Pose | Real-Time Metrics Tracked | Primary Alignment Checks |
| :--- | :--- | :--- |
| **Tree Pose (Vrikshasana)** | Aligned Hold (s) · Standing Leg · Pose Status | Straight standing leg, lifted foot & level shoulders |
| **Warrior II (Virabhadrasana II)** | Aligned Hold (s) · Front Knee · Pose Status | Front knee ~90°, strong back leg & level horizon arms |
| **Downward Dog (Adho Mukha Svanasana)** | Aligned Hold (s) · Hip V-Apex · Pose Status | Elevated hip apex, clean inverted V & lengthened legs |
| **Cobra Pose (Bhujangasana)** | Aligned Hold (s) · Spinal Arch · Pose Status | Lifted open chest, gentle arch & grounded hips |

Every exercise and yoga asana also includes a complete interactive 4-phase SVG tutorial inside **Learn Exercises**.

---

## Design & UI System

- **Theme:** Obsidian Charcoal & Coral
  - Charcoal canvas: `#0B0B0D`
  - Sidebar & elevated surfaces: `#121216` / `#1C1B21`
  - Frosted panels: `rgba(20, 19, 23, 0.90)`
  - Primary Electric Coral: `#FF6B4A` & Vermilion gradients (`#E84B2C → #FF8552`)
  - Secondary Amber Gold accent: `#F5A623`
  - Semantic status accents: Amber `#F5B942` (caution) & Crimson `#FF4D5E` (form warning / stop)
- **Typography:**
  - Headings & display: **Outfit**
  - Body & UI copy: **Plus Jakarta Sans**
  - Live telemetry, counters & labels: **IBM Plex Mono** (with bundled local `AdobeClean.otf` fallback)
- **Custom Components:** Chamfered HUD cards, pulsing status pills, animated coach audio equalizer, WebRTC iframe restyling, and matching OpenCV AR video overlays.

---

## System Architecture

```text
                       USER (Web Browser)
                               |
                               ▼
              Athlete Check-In Portal (SQLite Auth)
                               |
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
       Live Coach       Learn Exercises    Food & Supplements AI
  (WebRTC + MediaPipe)  (SVG Form Guides)  (Macro HUD + Chatbot)
            |                                     |
            ▼                         ┌───────────┴───────────┐
   OpenCV AR Skeleton                 ▼                       ▼
   & Exercise Detectors          Groq LLM Live        Smart Local Engine
            |                  (if API key set)       (works offline)
            ▼
   Rep/Set Sync & Voice
   Pipeline (Groq + gTTS)
            |
            ▼
    SQLite Database (data.db)
    & Session Log KPI Dashboard
```

---

## Technology Stack

| Technology | Version / Spec | Purpose |
| :--- | :--- | :--- |
| **Python** | 3.12 | Core runtime |
| **Streamlit** | `1.54.0` | Multi-view web app UI & state management |
| **streamlit-webrtc** | `0.64.5` | Real-time browser webcam streaming |
| **MediaPipe** | `0.10.21` | 33-point Pose Landmarker (`pose_landmarker_full.task`) |
| **OpenCV (headless)** | `4.10.0.84` | Frame flips, color conversion, and AR HUD overlays |
| **NumPy** | `1.26.4` | Angle & vector math (compatible with MediaPipe) |
| **Protobuf** | `>=4.25.3,<5` | Required by MediaPipe task bindings |
| **Pandas & PyArrow** | `2.2.3` / `19.0.1` | Workout history aggregation |
| **Groq SDK** | `>=0.12.0` | Live AI voice coaching cues & nutrition chatbot |
| **gTTS** | `2.5.3` | Text-to-speech voice playback |
| **python-dotenv** | `1.2.2` | Environment configuration support |
| **SQLite** | Built-in (`data.db`) | Persistent user profiles & exercise session logs |

---

## Project Structure

```text
FIT-AI-PERSONAL-FITNESS-COACH-/
├── .devcontainer/
│   └── devcontainer.json
├── core/
│   ├── __init__.py
│   └── base_exercise.py
├── detectors/
│   ├── __init__.py
│   ├── biceps_curl.py
│   ├── fitness_extras.py              # Jumping Jacks, High Knees & Plank Hold
│   ├── lunges.py
│   ├── pushup.py
│   ├── shoulder_press.py
│   ├── squat.py
│   └── yoga_poses.py                  # Tree Pose, Warrior II, Downward Dog & Cobra
├── ml_models/
│   ├── __init__.py
│   └── pose_landmarker_full.task
├── pages/
│   └── __init__.py
├── services/
│   ├── auth/
│   │   └── login_wall.py              # User ID + 4-digit PIN login, register & reset
│   ├── coaching/
│   │   ├── llm.py                     # Groq live voice cue generator
│   │   ├── nutrition_coach.py         # Macro calculator + Groq/local chatbot engine
│   │   ├── tts.py                     # gTTS audio synthesis
│   │   └── voice_pipeline.py          # Form-issue detection & speech cooldown
│   ├── config/
│   │   └── workout_config.py          # Exercise list, pose skeleton edges, metrics & prompt
│   ├── persistence/
│   │   └── exercise_repository.py     # SQLite users & exercises repository
│   ├── state/
│   │   └── session_defaults.py        # Default Streamlit session state keys
│   ├── tracking/
│   │   └── metrics.py                 # WebRTC processor ↔ session state sync
│   ├── ui/
│   │   ├── exercise_guide.py          # Learn Exercises view + SVG pose phases
│   │   ├── nutrition_view.py          # Food & Supplements AI chatbot UI
│   │   ├── style_loader.py            # CSS, local font & WebRTC iframe styler
│   │   └── yoga_view.py               # Standalone Yoga Studio (Live + Asana Library)
│   └── vision/
│       └── exercise_video_processor.py # MediaPipe PoseLandmarker + AR HUD overlays
├── static/
│   ├── AdobeClean.otf
│   └── style.css                      # Sapphire Blue theme & typography
├── main.py                            # App entry point, masthead, nav & live arena
├── packages.txt                       # Linux system libs for OpenCV/WebRTC deployments
├── requirements.txt                   # Pinned Python dependencies
└── README.md
```

> `data.db` is created automatically on first run inside the project directory.

---

## Installation & Usage

### 1. Open the project folder

Run commands from inside the repository root (required so relative paths for `static/` and `ml_models/` resolve properly):

```bash
cd FIT-AI-PERSONAL-FITNESS-COACH-
```

### 2. Create an isolated virtual environment (recommended)

Using a virtual environment prevents global `protobuf` / `numpy` version conflicts with MediaPipe.

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Run on localhost

```bash
streamlit run main.py --server.port 8501
```

Open **http://localhost:8501** in your browser.

### 4. Start using the app

1. Open **Register** to create a unique User ID and **4-digit PIN** (use **Login** → User ID → 4-digit PIN to sign back in, or **Forgot PIN** to reset your PIN anytime).
2. Browse **Learn Exercises** to study posture phases, camera angles, and common mistakes (click **Train →** to jump straight into a workout).
3. Use **Live Coach** to configure your exercise, sets, and reps in the sidebar, click **Start Workout →**, click **START** on the webcam widget, and allow browser camera access.
4. Open **Food & Supplements AI** to calculate your daily macros/hydration and chat about meals, protein targets, pre/post-workout nutrition, and supplements.

---

## Optional: Groq AI Setup

The app works **out of the box without any API key or external accounts**:
- **Live Coach** & **Yoga Studio** run full pose tracking, rep/hold counting, and AR overlays locally (voice coach shows `OFFLINE`).
- **Food & Supplements AI** automatically uses the built-in **Smart Local Engine** for personalized recommendations.

To enable **live Groq LLM** responses for voice cues and the nutrition chatbot, set `GROQ_API_KEY` as an environment variable, in `.env`, or inside the **Optional: Connect Groq API Key** expander in the Nutrition tab.

To enable **live Groq LLM** responses for both voice cues and the nutrition chatbot, provide a `GROQ_API_KEY` using any one of these methods:

- **Environment variable (PowerShell):**
  ```powershell
  $env:GROQ_API_KEY="gsk_your_api_key_here"
  ```
- **Streamlit secrets** (`.streamlit/secrets.toml`):
  ```toml
  GROQ_API_KEY = "gsk_your_api_key_here"
  ```
- **In-app session input:** Open **Food & Supplements AI → Optional: Connect Groq API Key for live LLM chat** to paste a key for the current browser session only.

---

## Troubleshooting

- **`TypeError: create(): incompatible function arguments` in MediaPipe (`TaskRunner.create`):**
  This happens when `protobuf>=5` is installed globally instead of `protobuf<5`. Use the project `.venv` and reinstall from `requirements.txt` (`mediapipe==0.10.21`, `protobuf==4.25.9`, `numpy==1.26.4`).
- **Slow first load (~30–60 seconds):**
  Normal on startup while MediaPipe initializes the pose landmarker and TensorFlow Lite XNNPACK delegate.
- **Camera not showing / permission blocked:**
  Verify browser camera permissions for `http://localhost:8501` and make sure no other application (e.g. Zoom/Teams/OBS) is locking your webcam.
- **File not found errors for `static/` or `ml_models/`:**
  Always launch `streamlit run main.py` from inside the `FIT-AI-PERSONAL-FITNESS-COACH-` directory.

---

## Future Scope

- Additional exercise detectors (deadlifts, plank holds, jumping jacks, lateral raises)
- Visual progress charts & weekly volume trends inside the Session Log
- Saved meal plans & grocery list export in the Nutrition Coach
- Workout rest timer & audio rep counter
- Mobile-responsive PWA wrapper & wearable integration

---

## Disclaimer

Exercise form feedback and nutrition/supplement recommendations provided by **FIT-AI-PERSONAL-FITNESS-COACH** are for general fitness education and informational purposes only — not medical advice. Consult a qualified physician, physiotherapist, or registered dietitian before starting a new exercise program or supplement regimen, especially if you are under 18, pregnant, or managing a health condition.
