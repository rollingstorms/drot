from __future__ import annotations

from PySide6.QtCore import Qt

from drot.keymap.types import KeyBinding


class KeymapRegistry:
    def __init__(self) -> None:
        self._bindings: dict[str, KeyBinding] = {}
        self._pending_prefix: str | None = None

    def bind(self, sequence: str, command_id: str, args: dict | None = None) -> None:
        self._bindings[sequence] = KeyBinding(sequence=sequence, command_id=command_id, args=args)

    def resolve(self, event) -> KeyBinding | None:
        seq = _event_to_sequence(event)
        if not seq:
            self._pending_prefix = None
            return None
        if self._pending_prefix:
            full = f"{self._pending_prefix} {seq}"
            binding = self._bindings.get(full)
            self._pending_prefix = None
            return binding
        if _is_prefix(seq, self._bindings):
            self._pending_prefix = seq
            return None
        return self._bindings.get(seq)


def _event_to_sequence(event) -> str:
    parts: list[str] = []
    mods_raw = event.modifiers()
    if _has_modifier(mods_raw, Qt.KeyboardModifier.ControlModifier):
        parts.append("Ctrl")
    if _has_modifier(mods_raw, Qt.KeyboardModifier.MetaModifier):
        parts.append("Meta")
    if _has_modifier(mods_raw, Qt.KeyboardModifier.ShiftModifier):
        parts.append("Shift")
    key = event.key()
    key_name = _key_to_name(key)
    if key_name:
        parts.append(key_name)
    return "+".join(parts)


def _key_to_name(key: int) -> str:
    if Qt.Key.Key_A <= key <= Qt.Key.Key_Z:
        return chr(key)
    if Qt.Key.Key_0 <= key <= Qt.Key.Key_9:
        return chr(key)
    if key == Qt.Key.Key_Backspace:
        return "Backspace"
    if key == Qt.Key.Key_Delete:
        return "Delete"
    if key == Qt.Key.Key_Enter or key == Qt.Key.Key_Return:
        return "Enter"
    return ""


def _is_prefix(seq: str, bindings: dict[str, KeyBinding]) -> bool:
    for key in bindings.keys():
        if key.startswith(seq + " "):
            return True
    return False


def _has_modifier(mods, modifier) -> bool:
    try:
        return bool(mods & modifier)
    except TypeError:
        mod_val = getattr(modifier, "value", modifier)
        mods_val = getattr(mods, "value", mods)
        try:
            return bool(mods_val & mod_val)
        except TypeError:
            return False
