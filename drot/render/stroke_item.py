from __future__ import annotations

from PySide6.QtGui import QPainterPath, QPen
from PySide6.QtWidgets import QGraphicsPathItem
from PySide6.QtCore import Qt


class StrokeItem(QGraphicsPathItem):
    def __init__(self, points: list[tuple[float, float]], stroke_id: int) -> None:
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
            Qt.GlobalColor.black,
            2.0,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
        )
        self.setPen(pen)
