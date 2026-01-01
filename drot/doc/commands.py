from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from drot.doc.document import Document, StrokeModel


class Command:
    def apply(self, doc: Document) -> None:
        raise NotImplementedError

    def invert(self, doc: Document) -> "Command":
        raise NotImplementedError


@dataclass
class AddStroke(Command):
    stroke: StrokeModel
    index: Optional[int] = None

    def apply(self, doc: Document) -> None:
        doc.add_stroke(self.stroke, index=self.index)

    def invert(self, doc: Document) -> "Command":
        idx = doc.index_of(self.stroke.id)
        return DeleteStroke(self.stroke.id, index=idx, snapshot=self.stroke)


@dataclass
class DeleteStroke(Command):
    stroke_id: int
    index: Optional[int] = None
    snapshot: Optional[StrokeModel] = None

    def apply(self, doc: Document) -> None:
        if self.snapshot is None:
            self.snapshot = doc.get_stroke(self.stroke_id)
        if self.index is None:
            self.index = doc.index_of(self.stroke_id)
        doc.delete_stroke(self.stroke_id)

    def invert(self, doc: Document) -> "Command":
        if self.snapshot is None:
            raise RuntimeError("DeleteStroke missing snapshot for undo.")
        return AddStroke(self.snapshot, index=self.index)


@dataclass
class ModifyStrokeStyle(Command):
    stroke_id: int
    new_style: dict
    previous_style: dict | None = None

    def apply(self, doc: Document) -> None:
        stroke = doc.get_stroke(self.stroke_id)
        if self.previous_style is None:
            self.previous_style = {
                "color": stroke.style.color,
                "width": stroke.style.width,
                "opacity": stroke.style.opacity,
            }
        stroke.style.color = self.new_style.get("color", stroke.style.color)
        stroke.style.width = self.new_style.get("width", stroke.style.width)
        stroke.style.opacity = self.new_style.get("opacity", stroke.style.opacity)

    def invert(self, doc: Document) -> "Command":
        if self.previous_style is None:
            raise RuntimeError("ModifyStrokeStyle missing previous style.")
        return ModifyStrokeStyle(self.stroke_id, self.previous_style)
