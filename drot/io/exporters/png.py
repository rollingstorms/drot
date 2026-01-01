from __future__ import annotations

from PySide6.QtGui import QPainter, QPixmap

from drot.doc.document import Document
from drot.pipeline.engine import PipelineEngine


def export_png(path: str, doc: Document, pipeline: PipelineEngine) -> None:
    width = 800
    height = 600
    canvas = QPixmap(width, height)
    canvas.fill()
    painter = QPainter(canvas)
    try:
        for stroke in doc.strokes_in_order():
            view_data = pipeline.run_view("pencil", stroke)
            points = view_data.get("render_points") or stroke.render_points()
            if len(points) < 2:
                continue
            for i in range(1, len(points)):
                x0, y0 = points[i - 1]
                x1, y1 = points[i]
                painter.drawLine(x0, y0, x1, y1)
    finally:
        painter.end()
    canvas.save(path, "PNG")
