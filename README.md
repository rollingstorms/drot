# Drot

Minimal, high-performance sketchpad for capturing drot samples and
building graph representations.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Groggy is required for storage and algorithms:

```bash
pip install groggy
```

Run:

```bash
python -m drot.app
```

Debug save bundle on close:

```bash
python -m drot.app --save-bundle drot.bundle
```

Smoothing toggle (enabled by default):
- Press `S` to toggle smoothing on/off for rendering.
- Press `Shift+S` to cycle smoothing strength (window size).
- Press `Z` to undo the last stroke.

## Notes

- macOS-first, PySide6 UI.
- Groggy is the source of truth for storage and CRUD operations.
- Every drot sample dict is stored as Groggy node attributes.
- Drot objects are thin refs over Groggy nodes/subgraphs (no duplicate storage).
