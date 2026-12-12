# Leap: Creator Mode Technical Overview

This document provides a detailed breakdown of the **Leap: Creator Mode** ecosystem. In this mode, the Agent acts as the animation engineer, while a local high-speed pipeline handles rendering, frame extraction, and verification.

---

## 📂 Key Directories & Files

### 1. Workspace (The Workbench)
- **`backend/leap/templates/examples/current_scene.py`**: The primary scratchpad. All new animation code should be written here.
- **`backend/leap/saved_scenes/`**: Persistent storage for completed scenes.

### 2. Output & Review (The Monitor)
- **`frontend/public/videos/preview.mp4`**: The latest rendered video.
- **`frontend/public/videos/frames/`**: Sequential PNG frames (extracted every 2s) for detailed visual inspection.
- **`frontend/public/videos/render_status.json`**: Real-time status sync between the backend render engine and the frontend UI.

## 🧠 Animation Planning & Creation

The Leap project operates in two distinct modes depending on how animations are triggered.

### Mode A: Automated Pipeline (Uses `nodes/` folder)
This is the production-ready autonomous system triggered via the **FastAPI/CLI** (`main.py` or `/api/animations/generate`).
- **Engine**: Uses a **LangGraph** workflow defined in `leap/workflow/graph.py`.
- **Execution**: The workflow steps are defined as modular functions in the `backend/leap/workflow/nodes/` folder.
- **Workflow Steps**:
    1. **`plan_scenes`**: Decomposes the prompt into a 4-5 scene storyboard.
    2. **`generate_code`**: Synthesizes Manim code based on the plan.
    3. **`execute_code`**: Runs the code in the render environment.
    4. **`error_correction`**: Automatically fixes syntax or Manim errors if a render fails.

### Mode B: Creator Mode (Agent-Driven)
This is the **interactive engineering environment** documented in `CREATOR_MODE.md`.
- **Engine**: The **Agent (AI Assistant)** replaces the automated LangGraph nodes.
- **Execution**: The Agent manually handles planning and code generation directly into `backend/leap/templates/examples/current_scene.py`.
- **Render Engine**: `watch_and_render.py` acts as the reactive bridge, rendering the code the moment the Agent (or user) saves it.

> [!NOTE]
> The `nodes/` folder contains the "brain" of the automated system. While you are in **Creator Mode**, these files are not actively triggered because *you* (as the Agent) are performing those cognitive steps manually.

---

## ⚙️ Execution Pipeline

The workflow follows a reactive **File Watcher -> Render -> Extract** loop:

1.  **Detection**: `watch_and_render.py` monitors the `templates/examples` folder.
2.  **Debouncing**: Changes are debounced for **2 seconds** to allow for multi-save operations without wasteful rendering.
3.  **Mode Detection**: The watcher scans the file for `# LEAP_VERTICAL`.
    - If found: Renders at **1080x1920 (9:16)**.
    - Otherwise: Renders at **1280x720 (16:9)**.
4.  **Manim Execution**: The script invokes `manim` in a headless Docker environment.
5.  **Frame Extraction**: `extract_frames.py` is automatically triggered post-render to generate review frames.
6.  **Status Reporting**: Progress (`rendering`, `success`, `error` + traceback) is written to `render_status.json`.

---

## 🛠 Role of Each Script

### 🟢 `watch_and_render.py`
- **Core Role**: The heartbeat of Creator Mode.
- **Logic**: Implements a `watchdog` observer that triggers the Manim CLI. It handles error catching and ensures the traceback is visible in the status logs.

### 🟢 `save_scene.py`
- **Core Role**: Persistence and organization.
- **Usage**: `python scripts/save_scene.py <SceneName>`
- **Logic**: Moves the current code, video, audio (.wav), and subtitles (.srt) into a dedicated folder in `saved_scenes/`. It also cleans up the temporary review frames.

### 🟢 `extract_frames.py`
- **Core Role**: Visual review utility.
- **Usage**: `python scripts/extract_frames.py <video_path> <interval>`
- **Logic**: Uses `ffmpeg` to extract high-quality JPEGs from the video at a defined interval (default 2s).

### 🟢 `render_chain.py`
- **Core Role**: Scalability for complex projects.
- **Usage**: `python scripts/render_chain.py <file> <OutputName>`
- **Logic**: Prevents Docker `ParseError` (memory limits) by rendering each `Scene` class in a file sequentially in fresh processes, then concatenating them using `ffmpeg`.

---

## 🎬 Operating Modes

| Mode | Trigger | Requirement | Best For |
|---|---|---|---|
| **Standard** | Default | 16:9 Layout | YouTube, Lectures |
| **Vertical** | `# LEAP_VERTICAL` | 9:16 Layout | Shorts, Reels, TikTok |
| **Voiceover** | `VoiceoverScene` | `KokoroService` | Automated Narrated Content |

---

## 🚨 Troubleshooting Common Issues

| Issue | Cause | Fix |
|---|---|---|
| Traceback in status | Python syntax/Manim error | Check Terminal 1 logs or `render_status.json` |
| Video not updating | Watcher died | Restart `watch_and_render.py` in Terminal 1 |
| Render timed out | Scene too complex | Split into classes and use `render_chain.py` |
