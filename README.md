# APIDocGenerator v1.2

A modern, high-performance API documentation management and generation tool built with PySide6. Designed specifically for Windows 11, it offers a fluid native visual experience and powerful Markdown editing capabilities.

## 🌟 Introduction

APIDocGenerator is designed to simplify the workflow of writing and maintaining C-style API documentation. With its structured editor and real-time preview system, you can rapidly generate standardized Markdown documentation from code prototypes and export them into beautiful HTML pages for team sharing.

## ✨ Key Features

*   **Modern Windows 11 Visuals**: Full support for Mica effects, native rounded corners, and Aero Snap layouts, blending perfectly with the system aesthetics.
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

## 🚀 Usage

### For End Users

You can run the application directly using the pre-compiled executable without installing Python:

1.  Download **`APIDocGenerator_v1.2.exe`**.
2.  Double-click to launch.

### For Developers (Running from Source)

Ensure you have Python 3.8+ installed, then install the dependencies:

```bash
pip install -r requirements.txt
```

Launch the application:

```bash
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
