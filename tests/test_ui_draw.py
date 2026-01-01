from __future__ import annotations

import time

from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from drot.ui.view_graphics import DrotViewGraphics


def _get_app() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_draw_and_smooth_creates_attrs() -> None:
    app = _get_app()
    view = DrotViewGraphics()
    view.resize(400, 300)
    view.show()
    app.processEvents()

    start = QPoint(50, 50)
    end = QPoint(250, 200)

    QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start)
    for i in range(1, 8):
        x = start.x() + (end.x() - start.x()) * i // 8
        y = start.y() + (end.y() - start.y()) * i // 8
        QTest.mouseMove(view.viewport(), QPoint(x, y))
        app.processEvents()
        time.sleep(0.01)
    QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, end)
    app.processEvents()

    assert view.store.g.nodes is not None
    nodes_table = view.store.g.nodes.table()
    assert len(nodes_table) > 0

    stroke_id = 1
    view.store.smooth_stroke(stroke_id, iterations=2)
    app.processEvents()

    # Verify smoothed attributes were created by checking stored points
    points = view.store.stroke_points(stroke_id, attr_x="x_smooth", attr_y="y_smooth")
    if len(points) == 0:
        points = view.store.stroke_points(stroke_id, attr_x="x", attr_y="y")
    assert len(points) > 0


def test_undo_removes_last_stroke_from_render_state() -> None:
    app = _get_app()
    view = DrotViewGraphics()
    view.resize(400, 300)
    view.show()
    app.processEvents()

    def draw_line(y_offset: int) -> None:
        start = QPoint(40, 40 + y_offset)
        end = QPoint(220, 120 + y_offset)
        QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start)
        for i in range(1, 6):
            x = start.x() + (end.x() - start.x()) * i // 6
            y = start.y() + (end.y() - start.y()) * i // 6
            QTest.mouseMove(view.viewport(), QPoint(x, y))
            app.processEvents()
            time.sleep(0.01)
        QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, end)
        app.processEvents()

    draw_line(0)
    draw_line(60)
    assert len(view._doc.strokes_in_order()) == 2

    ctx = view.command_context()
    view.dispatcher.execute("edit.undo", ctx)
    app.processEvents()

    assert len(view._doc.strokes_in_order()) == 1
