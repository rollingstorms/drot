from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class KeyBinding:
    sequence: str
    command_id: str
    args: dict | None = None
