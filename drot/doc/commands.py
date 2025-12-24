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
