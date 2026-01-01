from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class MenuItem:
    label: str
    command_id: str | None = None
    separator: bool = False


@dataclass
class MenuSpec:
    name: str
    items: list[MenuItem] = field(default_factory=list)
