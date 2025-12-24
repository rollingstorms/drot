from __future__ import annotations

from PySide6.QtGui import QPainterPath, QPen
from PySide6.QtWidgets import QGraphicsPathItem, QGraphicsScene
from PySide6.QtCore import Qt

from drot.doc.commands import AddStroke, Command, DeleteStroke
from drot.doc.document import StrokeModel
from drot.render.renderer import Renderer
from drot.render.stroke_item import StrokeItem


class QGraphicsRenderer(Renderer):
    def __init__(self, scene: QGraphicsScene) -> None:
        self._scene = scene
        self._items: dict[int, StrokeItem] = {}
        self._draft_item: QGraphicsPathItem | None = None

    def apply(self, command: Command) -> None:
        if isinstance(command, AddStroke):
            self._add_stroke(command.stroke)
            return
        if isinstance(command, DeleteStroke):
            self._remove_stroke(command.stroke_id)
            return

    def update_draft(self, points: list[tuple[float, float]]) -> None:
        if self._draft_item is None:
            self._draft_item = QGraphicsPathItem()
            pen = QPen(
                Qt.GlobalColor.black,
                2.0,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
            self._draft_item.setPen(pen)
            self._scene.addItem(self._draft_item)
        path = QPainterPath()
        if points:
            x0, y0 = points[0]
            path.moveTo(x0, y0)
            for x, y in points[1:]:
                path.lineTo(x, y)
        self._draft_item.setPath(path)

    def clear_draft(self) -> None:
        if self._draft_item is None:
            return
        self._scene.removeItem(self._draft_item)
        self._draft_item = None

    def _add_stroke(self, stroke: StrokeModel) -> None:
        points = stroke.render_points()
        item = StrokeItem(points, stroke.id)
        self._scene.addItem(item)
        self._items[stroke.id] = item

    def _remove_stroke(self, stroke_id: int) -> None:
        item = self._items.pop(stroke_id, None)
        if item is None:
            return
        self._scene.removeItem(item)
