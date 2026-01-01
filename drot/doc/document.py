from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from drot.core.models import Sample


@dataclass
class StrokeStyle:
    color: str = "black"
    width: float = 2.0
    opacity: float = 1.0


@dataclass
class ToolConfig:
    smoothing_enabled: bool = True
    smoothing_window: int = 5


@dataclass
class StrokeModel:
    id: int
    samples: list[Sample]
    style: StrokeStyle = field(default_factory=StrokeStyle)
    smoothed_points: list[tuple[float, float]] | None = None
    derived: dict = field(default_factory=dict)

    def points(self) -> list[tuple[float, float]]:
        return [(s.x, s.y) for s in self.samples]

    def render_points(self) -> list[tuple[float, float]]:
        if "render_points" in self.derived:
            return self.derived["render_points"]
        if self.smoothed_points:
            return self.smoothed_points
        return self.points()


class Document:
    def __init__(self) -> None:
        self._strokes: dict[int, StrokeModel] = {}
        self._order: list[int] = []
        self._next_id = 1
        self.tool_config = ToolConfig()

    def next_stroke_id(self) -> int:
        stroke_id = self._next_id
        self._next_id += 1
        return stroke_id

    def add_stroke(self, stroke: StrokeModel, index: Optional[int] = None) -> None:
        self._strokes[stroke.id] = stroke
        if index is None or index >= len(self._order):
            self._order.append(stroke.id)
        else:
            self._order.insert(index, stroke.id)

    def delete_stroke(self, stroke_id: int) -> None:
        self._strokes.pop(stroke_id, None)
        try:
            self._order.remove(stroke_id)
        except ValueError:
            pass

    def get_stroke(self, stroke_id: int) -> StrokeModel:
        return self._strokes[stroke_id]

    def index_of(self, stroke_id: int) -> int:
        return self._order.index(stroke_id)

    def strokes_in_order(self) -> list[StrokeModel]:
        return [self._strokes[sid] for sid in self._order if sid in self._strokes]

    def has_stroke(self, stroke_id: int) -> bool:
        return stroke_id in self._strokes
