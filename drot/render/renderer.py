from __future__ import annotations

from drot.doc.commands import Command


class Renderer:
    def apply(self, command: Command) -> None:
        raise NotImplementedError

    def update_draft(self, points: list[tuple[float, float]]) -> None:
        raise NotImplementedError

    def clear_draft(self) -> None:
        raise NotImplementedError

    def has_stroke(self, stroke_id: int) -> bool:
        return False

    def update_stroke_geometry(self, stroke_id: int, points: list[tuple[float, float]]) -> None:
        return None
