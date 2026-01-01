from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class ToolboxPanelSpec:
    id: str
    title: str
    order: int
    when: Callable[[object], bool]
    build_widget: Callable[[object], object]


class ToolboxRegistry:
    def __init__(self) -> None:
        self._panels: list[ToolboxPanelSpec] = []

    def register(self, panel: ToolboxPanelSpec) -> None:
        self._panels.append(panel)

    def list(self) -> list[ToolboxPanelSpec]:
        return sorted(self._panels, key=lambda panel: panel.order)
