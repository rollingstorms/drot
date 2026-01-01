from __future__ import annotations

import json
from pathlib import Path

from drot.keymap.registry import KeymapRegistry


def load_keymap(path: str | Path, keymap: KeymapRegistry) -> None:
    path = Path(path)
    if not path.exists():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    for seq, command in data.items():
        keymap.bind(seq, command)


def default_keymap_path() -> Path:
    return Path.home() / ".config" / "drot" / "keymap.json"


def load_user_keymap(keymap: KeymapRegistry) -> None:
    load_keymap(default_keymap_path(), keymap)


def save_keymap(path: str | Path, keymap: KeymapRegistry) -> None:
    path = Path(path)
    data = {seq: binding.command_id for seq, binding in keymap._bindings.items()}
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
