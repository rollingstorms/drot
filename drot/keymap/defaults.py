from __future__ import annotations

from drot.keymap.registry import KeymapRegistry


def load_default_keymap(keymap: KeymapRegistry) -> None:
    keymap.bind("Ctrl+Z", "edit.undo")
    keymap.bind("Meta+Z", "edit.undo")
    keymap.bind("Z", "edit.undo")
    keymap.bind("Ctrl+Y", "edit.redo")
    keymap.bind("Meta+Shift+Z", "edit.redo")
    keymap.bind("Delete", "stroke.delete_selection")
    keymap.bind("Backspace", "stroke.delete_selection")
    keymap.bind("Ctrl+K Ctrl+S", "file.save_as")
    keymap.bind("B", "tool.brush")
    keymap.bind("V", "tool.select")
    keymap.bind("E", "tool.eraser")
    keymap.bind("Ctrl+E", "file.export_png")
    keymap.bind("Meta+E", "file.export_png")
    keymap.bind("Ctrl+Alt+G", "view.backend_gpu")
    keymap.bind("Ctrl+Alt+C", "view.backend_cpu")
