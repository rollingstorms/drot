from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ToolboxState:
    open: bool = False
    pinned: bool = False
