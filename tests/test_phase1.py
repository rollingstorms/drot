from __future__ import annotations

import json
from pathlib import Path

from drot.commands.dispatcher import CommandDispatcher
from drot.commands.registry import CommandRegistry
from drot.commands.types import CommandContext, CommandSpec
from drot.doc.document import Document, StrokeModel
from drot.doc.history import History
from PySide6.QtCore import Qt

from drot.keymap.registry import KeymapRegistry
from drot.keymap.defaults import load_default_keymap
from drot.io.project.save import save_project
from drot.io.project.load import load_project


class _Event:
    def __init__(self, key: int, modifiers: int) -> None:
        self._key = key
        self._mods = modifiers

    def key(self) -> int:
        return self._key

    def modifiers(self) -> int:
        return self._mods


def test_keymap_resolve_default() -> None:
    keymap = KeymapRegistry()
    load_default_keymap(keymap)
    binding = keymap.resolve(_Event(90, Qt.KeyboardModifier.ControlModifier.value))
    assert binding is not None
    assert binding.command_id == "edit.undo"


def test_command_registry_dispatch() -> None:
    registry = CommandRegistry()
    called = {"ok": False}

    def run(ctx, args=None):
        called["ok"] = True

    registry.register(CommandSpec(id="test.cmd", label="Test", category="test", run=run))
    dispatcher = CommandDispatcher(registry)
    ctx = CommandContext(
        doc=Document(),
        history=History(Document()),
        renderer=None,
        store=None,
        view=None,
        apply_command=lambda cmd: None,
    )
    assert dispatcher.execute("test.cmd", ctx)
    assert called["ok"]


def test_project_save_load_roundtrip_minimal(tmp_path: Path) -> None:
    doc = Document()
    stroke = StrokeModel(id=1, samples=[])
    doc.add_stroke(stroke)
    save_project(tmp_path, doc)
    loaded = load_project(tmp_path)
    assert loaded.has_stroke(1)
