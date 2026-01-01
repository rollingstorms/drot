from __future__ import annotations

from PySide6.QtGui import QPainterPath, QPen
from PySide6.QtWidgets import QGraphicsPathItem
from PySide6.QtCore import Qt


class StrokeItem(QGraphicsPathItem):
    def __init__(
        self,
        points: list[tuple[float, float]],
        stroke_id: int,
        color: str = "black",
        width: float = 2.0,
        opacity: float = 1.0,
    ) -> None:
        super().__init__()
        self.setFlag(QGraphicsPathItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setData(0, stroke_id)
        path = QPainterPath()
        if points:
            x0, y0 = points[0]
            path.moveTo(x0, y0)
            for x, y in points[1:]:
                path.lineTo(x, y)
        self.setPath(path)
        pen = QPen(
            Qt.GlobalColor.black if color == "black" else Qt.GlobalColor.black,
            width,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
        )
        self.setPen(pen)
        self.setOpacity(opacity)

    def update_style(self, color: str, width: float, opacity: float) -> None:
        pen = self.pen()
        pen.setWidthF(width)
        if color == "black":
            pen.setColor(Qt.GlobalColor.black)
        self.setOpacity(opacity)
        self.setPen(pen)

    def update_points(self, points: list[tuple[float, float]]) -> None:
        path = QPainterPath()
        if points:
            x0, y0 = points[0]
            path.moveTo(x0, y0)
            for x, y in points[1:]:
                path.lineTo(x, y)
        self.setPath(path)
