# Leap: AI-Powered Educational Animation Engine

**Leap** turns natural language STEM and programming concepts into rendered **Manim** video animations with synchronized voiceovers and subtitles.

It supports two workflows:
1. **Automated Pipeline (Web UI / CLI)** — A **LangGraph** workflow (`validate_input → plan_scenes → generate_code → validate_code → execute_code → error_correction`) served via **FastAPI** and a **React/Vite** frontend.
2. **Creator Mode (Interactive Studio)** — A hot-reloading Manim render loop (`watch_and_render.py`) where you or an IDE AI agent edit `current_scene.py` and get automatic 16:9 / 9:16 rendering, frame extraction, `.srt` subtitle generation, and live UI preview.

---

## Prerequisites

- **Docker & Docker Compose** (includes Python 3.10, Manim 0.19, TeXLive, Cairo, Pango, FFmpeg, and the built React frontend)
- **Optional (for Automated Mode):** An `OPENAI_API_KEY` (or set `MOCK_MODE=true` in `.env` to test offline)
- **Optional (for local Kokoro TTS in Creator Mode):** A Kokoro TTS HTTP endpoint listening on port `5000` (configurable via `KOKORO_SERVER_URL`)
- **Optional (for local frontend/backend dev without Docker):** Node.js 20+ and Python 3.10+ with Manim system dependencies

---

## Quick Start (Docker — Recommended on All OSes)

### 1. Configure Environment
```bash
cp .env.example .env
# Edit .env and set OPENAI_API_KEY (or keep MOCK_MODE=true for offline testing)
```

### 2. Build & Start
```bash
docker compose up --build -d
```
Once running, open **`http://localhost:8000`**.

- **Automated Generator tab:** Enter a topic/question (10–140 chars), select an explanation level, and generate a video.
- **Creator Mode Preview tab:** Watches `frontend/public/videos/render_status.json` and live-reloads `preview.mp4`.

---

## Running Creator Mode

### Terminal 1: Start the Smart Watcher
```bash
docker compose exec leap python -u scripts/watch_and_render.py
```
*(Use `-u` for unbuffered logs.)*

### Terminal 2 / IDE: Edit & Iterate
1. Edit [`backend/leap/templates/examples/current_scene.py`](backend/leap/templates/examples/current_scene.py) (add `# LEAP_VERTICAL` on line 1 for 9:16 vertical Shorts/Reels).
2. On save (2s debounce), the watcher renders the scene, updates `frontend/public/videos/preview.mp4` + `preview.srt`, and extracts PNG frames every 2s into `frontend/public/videos/frames/`.
3. Archive a finished scene (code, video, audio, subtitles) to `backend/leap/saved_scenes/<SceneName>/` (ignored by git):
   ```bash
   docker compose exec leap python scripts/save_scene.py MySceneName
   ```
4. For multi-class large scenes that exceed single-process memory, render sequentially and stitch via FFmpeg:
   ```bash
   docker compose exec leap python scripts/render_chain.py templates/examples/current_scene.py OutputName
   ```

See [`CREATOR_MODE.md`](CREATOR_MODE.md) and [`creator_mode_overview.md`](creator_mode_overview.md) for the full Creator Mode prompt & engineering reference.

---

## CLI & Local Development (Without Docker)

### Backend CLI
```bash
cd backend
pip install -r requirements.txt
python -m leap.main run "Explain how gradient descent works" --quality low --level normal
```

### Frontend Dev Server (Hot Reload on `:8080`, proxies `/api` to `:8000`)
```bash
cd frontend
npm install
npm run dev
```

---

## Running Tests

Inside Docker:
```bash
docker compose exec leap python -m tests.run_tests --no-e2e -v
```

Or locally inside your Python environment (from `backend/`):
```bash
python -m tests.run_tests --no-e2e -v
```

---

## Project Structure

```text
leap/
├── backend/
│   ├── leap/
│   │   ├── api/            # FastAPI app, routes, schemas, job services
│   │   ├── assets/         # Shared background assets
│   │   ├── core/           # Config and structured JSON logging
│   │   ├── models/         # Pydantic structured output models
│   │   ├── prompts/        # Versioned LangGraph prompt templates
│   │   ├── services/       # LLM, MockLLM, Manim, Kokoro TTS, Storage, Supabase, Email
│   │   ├── templates/      # Base VoiceoverScene, API docs, and example scenes
│   │   ├── tools/          # Prompt management CLI
│   │   └── workflow/       # LangGraph StateGraph & nodes
│   ├── scripts/            # watch_and_render, extract_frames, render_chain, save_scene
│   └── tests/              # Unit, integration, API, and E2E test suite
├── frontend/               # React 18 + Vite + TypeScript + Tailwind + shadcn/ui
├── instructional_notebooks/# Prototype & LangGraph walkthrough notebooks
├── Dockerfile              # Multi-stage Node + Python/Manim/TeXLive image
├── docker-compose.yml      # Production base (+ optional nginx profile)
├── docker-compose.override.yml # Local dev override (1 replica, live volume mounts)
├── nginx.conf              # Reverse proxy config for production profile
├── .env.example            # Environment variable template
├── CREATOR_MODE.md         # Manim Expert system prompt & Creator Mode guide
└── creator_mode_overview.md# Technical deep-dive of Creator Mode
```
