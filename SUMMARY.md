# API Doc Generator Project Summary

### 1. Project Goal
Develop a desktop utility (PySide6) for managing and generating API documentation. It features a modern Windows 11 UI and focuses on high-fidelity Markdown generation/import compatible with the `New-ch-switch-api-design.md` template.

### 2. Key Features
*   **Modern Navigation Rail**: Minimalist side sidebar with intuitive icons for Import, Export, Preview toggle, and Theme settings.
*   **Hybrid Preview System**:
    *   **Integrated Mode**: Fixed sidebar preview with a `QSplitter` for a stable, artifact-free experience.
    *   **Floating Mode**: Pop-out functionality that moves the preview to a dedicated, separate window for multi-monitor workflows.
*   **Multi-API Support**: Browser-like tabbed interface with rounded corners, closable tabs, and a quick "+" add button.
*   **Flattened Structured Editor**: Single scrollable view for all API fields, removing nested tabs for faster editing.
*   **Smart Prototype Parser**: Automatically extracts parameter names from C function signatures to pre-populate tables.
*   **Dual-Mode Preview**: Toggle between raw Markdown source (**monospaced**) and rendered rich text view.
*   **Robust Import Engine**: 
    *   Line-by-line parser capable of restoring complex Markdown structures.
    *   **Smart Dedent**: Automatically removes Markdown indentation while preserving relative alignment.
*   **Customizable Document Title**: Set a global title for the entire documentation set, reflected in Markdown H1 and HTML title.

### 3. Repository Context
*   **`main.py`**: The entry point and primary UI logic. (Current Version: **v1.0**)
*   **`README.md`**: New user-facing documentation with app introduction and usage guides.
*   **`ui/utils/native_window.py`**: Handles native Windows features (Mica, rounded corners) and custom title bar events.
*   **`ui/styles/theme_manager.py`**: Handles dynamic theming and font management.
*   **`core/config_manager.py`**: Manages `settings.ini` for persistence.
*   **`assets/`**: SVG icons including custom Import/Export assets.

### 4. Recent Development Progress (Commit: c018499)
*   **Build Optimization & Single-File Support**:
    *   Updated `build_exe.bat` to support **Single-File EXE (`--onefile`)** generation for easier distribution.
    *   Excluded `WebEngine` modules in the build process to further reduce executable size.
    *   Updated application name to `APIDocGenerator` in `app_name.txt`.
*   **Hybrid Preview Implementation**:
    *   Developed a `PreviewWindow` class for detached documentation viewing.
    *   Implemented pop-out/attach logic to smoothly transition content between main and floating windows.
    *   Resolved Mica ghosting artifacts by avoiding native `QDockWidget` drag operations in favor of a hybrid approach.
*   **UI/UX Refinement**:
    *   **Polished Tab Bar**: Added rounded top corners, full-name tooltips, and beautified scroll buttons.
    *   **Themed Scrollbars**: Applied custom themed scrollbar styles to both the main window and the floating preview.
    *   **Source View Optimization**: Enforced monospaced font for raw Markdown preview to improve code readability.
    *   **Layout Adjustments**: Increased default window size to 1000x950 (optimized for dockable workflow).
*   **Core Stability**:
    *   Fixed `NativeWindowMixin` mouse event blocking to allow interaction with floating window controls and dock-style buttons.
    *   Resolved f-string escaping errors in QSS styling that caused runtime `NameError`.
*   **Release Prep (v1.0)**:
    *   Added `VERSION = "1.0"` to `main.py`.
    *   Updated window titles for main and preview windows.
    *   Created a comprehensive, GitHub-style `README.md`.

---
*Updated on: 2026-05-14*
