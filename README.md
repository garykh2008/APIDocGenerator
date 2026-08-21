# APIDocGenerator v2.0

A modern, high-performance API documentation management and generation tool built as a **FastAPI + React web app** (with an optional pywebview desktop shell). Run it locally or self-host it on a VPS and access it from any browser.

## 🌟 Introduction

APIDocGenerator is designed to simplify the workflow of writing and maintaining C-style API documentation. With its structured editor and real-time preview system, you can rapidly generate standardized Markdown documentation from code prototypes and export them into beautiful HTML pages for team sharing.

## ✨ Key Features

*   **Tabbed API Management**: A browser-like tab interface that allows editing multiple API entries simultaneously. **Support for drag-and-drop reordering** ensures your documentation structure is exactly how you want it.
*   **Hybrid Preview System**: 
    *   **Integrated Mode**: Real-time rendered Markdown preview fixed within the main sidebar.
    *   **Floating Mode**: Pop out the preview into a dedicated, separate window for multi-monitor workflows.
*   **Smart Prototype Parser**: Automatically extracts parameter names from C function signatures, saving time on manual entry.
*   **Structured Editor**: Specialized UI for parameters, Structures, and Enums with smart auto-completion support. Includes a **Paste C Code** helper that automatically detects struct and enum names.
*   **Robust Import & Export**:
    *   **Powerful Import Engine**: Parse existing Markdown API documents back into the structured editor. Now with **enhanced robustness** for handling empty parameter descriptions and complex formatting.
    *   **High-Quality Export**: Export to static HTML pages featuring syntax highlighting, sidebar navigation, and search. Supports **simultaneous export** of both HTML and Markdown files.
    *   **Advanced Filtering**: HTML exports now feature category and source filters in the sidebar for easier navigation of large documentation sets.
*   **Dynamic Theming**: Multiple built-in professional themes (Nord, Cyber, Ocean, Dracula) with instant global color and font switching.

## 🏗️ Architecture

The app is a **FastAPI backend + React (Vite) frontend**. It can run in two shells:

* **Web app** (recommended for local/VPS): FastAPI serves both the REST API and the built React SPA on a single port. Access it from any browser.
* **Desktop app** (optional): the same backend wrapped in a `pywebview` native window via `python main.py`.

Pure logic (`backend/parser.py`, `backend/exporter.py`) has no native dependencies, so the web deployment runs headless on any server.

## 🚀 Deployment (Web)

### Option A — Docker (recommended)

```bash
cp .env.example .env      # set APIDOC_PASSWORD (and optionally APIDOC_PORT)
docker compose up -d --build
```

Then open `http://<host>:8000`. Project data and settings persist in `./data` (mounted volume). Leaving `APIDOC_PASSWORD` empty disables the login gate (only advisable on a trusted/internal network).

### Option B — Native Python + Node

Requires Python 3.9+ and Node 18+.

```powershell
# One-shot: build the frontend and serve everything on :8000
./run.ps1

# Or development mode: backend (:8000) + Vite dev server (:5173) with hot reload
./dev.ps1
```

Set a password before launching if the host is exposed:

```powershell
$env:APIDOC_PASSWORD = "your-secret"; ./run.ps1
```

### Configuration (environment variables)

| Variable | Purpose | Default |
|----------|---------|---------|
| `APIDOC_PASSWORD` | Shared access password (empty = open) | *(empty)* |
| `APIDOC_SECRET` | Token signing key | derived from password |
| `APIDOC_DATA_DIR` | Where `projects.db` + `settings.ini` live | `./data` |

### Desktop mode (optional)

```bash
pip install -r requirements-desktop.txt
python main.py
```

### Quick Start Guide

1.  **Add API**: Click the `+` button at the end of the tab bar.
2.  **Fill Details**: Enter the API name, category, C prototype, and description.
3.  **Reorder**: Simply **drag and drop** tabs to rearrange your API sequence.
4.  **Preview & Refine**: Toggle between "Rendered" or "Source" in the preview panel to ensure formatting is correct.
5.  **Export Results**: Click the Export button in the navigation rail to save as HTML or copy the Markdown source.
6.  **Import Existing**: Drag and drop a `.md` file into the window or use the Import button to load existing docs.

---

*This project was developed with the assistance of Gemini CLI.*
