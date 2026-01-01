from __future__ import annotations

from PySide6.QtGui import QPainterPath, QPen
from PySide6.QtWidgets import QGraphicsPathItem, QGraphicsScene
from PySide6.QtCore import Qt

from drot.doc.commands import AddStroke, Command, DeleteStroke, ModifyStrokeStyle
from drot.doc.document import StrokeModel
from drot.render.renderer import Renderer
from drot.render.stroke_item import StrokeItem


class QGraphicsRenderer(Renderer):
    def __init__(self, scene: QGraphicsScene) -> None:
        self._scene = scene
        self._items: dict[int, StrokeItem] = {}
        self._draft_item: QGraphicsPathItem | None = None
        self._draft_path: QPainterPath | None = None
        self._draft_last_len = 0

    def apply(self, command: Command) -> None:
        if isinstance(command, AddStroke):
            self._add_stroke(command.stroke)
            return
        if isinstance(command, DeleteStroke):
            self._remove_stroke(command.stroke_id)
            return
        if isinstance(command, ModifyStrokeStyle):
            self._update_style(command.stroke_id, command.new_style)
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
        if self._draft_path is None or len(points) < self._draft_last_len:
            self._draft_path = QPainterPath()
            self._draft_last_len = 0
        if not points:
            self._draft_item.setPath(QPainterPath())
            self._draft_last_len = 0
            return
        if self._draft_last_len == 0:
            x0, y0 = points[0]
            self._draft_path.moveTo(x0, y0)
            self._draft_last_len = 1
        for x, y in points[self._draft_last_len :]:
            self._draft_path.lineTo(x, y)
        self._draft_last_len = len(points)
        self._draft_item.setPath(self._draft_path)

    def clear_draft(self) -> None:
        if self._draft_item is None:
            return
        self._scene.removeItem(self._draft_item)
        self._draft_item = None
        self._draft_path = None
        self._draft_last_len = 0

    def has_stroke(self, stroke_id: int) -> bool:
        return stroke_id in self._items

    def _add_stroke(self, stroke: StrokeModel) -> None:
        points = stroke.render_points()
        item = StrokeItem(
            points,
            stroke.id,
            color=stroke.style.color,
            width=stroke.style.width,
            opacity=stroke.style.opacity,
        )
        item.setCacheMode(item.CacheMode.DeviceCoordinateCache)
        self._scene.addItem(item)
        self._items[stroke.id] = item

    def _remove_stroke(self, stroke_id: int) -> None:
        item = self._items.pop(stroke_id, None)
        if item is None:
            return
        self._scene.removeItem(item)

    def _update_style(self, stroke_id: int, style: dict) -> None:
        item = self._items.get(stroke_id)
        if item is None:
            return
        item.update_style(
            color=style.get("color", "black"),
            width=style.get("width", 2.0),
            opacity=style.get("opacity", 1.0),
        )

    def update_stroke_geometry(self, stroke_id: int, points: list[tuple[float, float]]) -> None:
        item = self._items.get(stroke_id)
        if item is None:
            return
        item.update_points(points)
