from __future__ import annotations

import time
from typing import Optional

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPainter, QPen, QPixmap
from PySide6.QtWidgets import QWidget

from drot.core.capture import DrotRecorder
from drot.core.store import DrotStore


class DrotField(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StaticContents)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)  # Accept keyboard input
        try:
            import groggy as gr
        except ModuleNotFoundError as exc:
            raise RuntimeError("Groggy is required. Install it via pip.") from exc
        self._store = DrotStore(graph=gr.Graph())
        self._recorder = DrotRecorder(store=self._store)
        self._strokes: list[list[QPointF]] = []
        self._stroke_ids: list[int] = []
        self._current_points: Optional[list[QPointF]] = None
        self._use_smoothed = True
        self._min_draw_dist = 2.0
        self._backing_raw = QPixmap(self.size())
        self._backing_raw.fill(Qt.GlobalColor.white)
        self._backing_smooth = QPixmap(self.size())
        self._backing_smooth.fill(Qt.GlobalColor.white)
        self._snapshot_interval = 10
        self._raw_snapshots: list[tuple[int, QPixmap]] = []
        self._smooth_snapshots: list[tuple[int, QPixmap]] = []
        self._smoothed_points: dict[int, list[QPointF]] = {}

    @property
    def store(self) -> DrotStore:
        return self._store

    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self._recorder.start_stroke()
        stroke = self._recorder.current
        self._current_points = []
        self._strokes.append(self._current_points)
        if stroke is not None:
            self._stroke_ids.append(stroke.id)
        self._handle_sample(event)

    def mouseMoveEvent(self, event) -> None:
        if self._current_points is None:
            return
        self._handle_sample(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self._handle_sample(event)
        stroke = self._recorder.current
        self._recorder.end_stroke()
        if self._current_points:
            self._commit_stroke_to_backing(self._backing_raw, self._current_points)
            self._maybe_snapshot_raw()
        self._current_points = None
        # Auto-smooth the stroke if smoothed rendering is enabled
        if self._use_smoothed and stroke is not None:
            self._store.smooth_stroke(stroke.id, iterations=10)
            self._append_smoothed_stroke(stroke.id)
        self.update()

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_S:
            self._use_smoothed = not self._use_smoothed
            if self._use_smoothed and self._stroke_ids:
                # Smooth only the last stroke when enabling
                stroke_id = self._stroke_ids[-1]
                self._store.smooth_stroke(stroke_id, iterations=10)
                self._append_smoothed_stroke(stroke_id)
            self.update()
            return
        # Undo: Ctrl+Z on Windows/Linux, Cmd+Z on Mac, or just Z
        if event.key() == Qt.Key.Key_Z and (
            event.modifiers() & Qt.KeyboardModifier.ControlModifier
            or event.modifiers() & Qt.KeyboardModifier.MetaModifier
            or event.modifiers() == Qt.KeyboardModifier.NoModifier
        ):
            self._undo_last_stroke()
            return
        super().keyPressEvent(event)

    def _handle_sample(self, event) -> None:
        pos = event.position()
        point = QPointF(pos.x(), pos.y())
        appended = False
        if self._current_points is not None:
            if not self._current_points:
                self._current_points.append(point)
                appended = True
            else:
                last = self._current_points[-1]
                dx = point.x() - last.x()
                dy = point.y() - last.y()
                if (dx * dx + dy * dy) ** 0.5 >= self._min_draw_dist:
                    self._current_points.append(point)
                    appended = True
        t = time.perf_counter()
        self._recorder.record_sample(t=t, x=point.x(), y=point.y())
        if appended:
            self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            pen = QPen(
                Qt.GlobalColor.black,
                2.0,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
            painter.setPen(pen)
            if self._use_smoothed:
                painter.drawPixmap(0, 0, self._backing_smooth)
            else:
                painter.drawPixmap(0, 0, self._backing_raw)
            if self._use_smoothed:
                self._draw_current(painter)
            else:
                self._draw_current(painter)
        finally:
            painter.end()

    def resizeEvent(self, event) -> None:
        if self.width() <= 0 or self.height() <= 0:
            return
        self._backing_raw = self._resize_backing(self._backing_raw)
        self._backing_smooth = self._resize_backing(self._backing_smooth)
        super().resizeEvent(event)

    def _draw_current(self, painter: QPainter) -> None:
        if not self._current_points:
            return
        self._draw_points(painter, self._current_points)

    def _undo_last_stroke(self) -> None:
        if not self._stroke_ids:
            return
        stroke_id = self._stroke_ids.pop()
        if self._strokes:
            self._strokes.pop()
        self._smoothed_points.pop(stroke_id, None)
        # Actually delete from graph
        self._store.delete_stroke(stroke_id, defer=True)
        self._rebuild_backings_from_snapshots()
        self.update()

    def _draw_points(self, painter: QPainter, points: list[QPointF]) -> None:
        if len(points) < 2:
            return
        for i in range(1, len(points)):
            painter.drawLine(points[i - 1], points[i])

    def _commit_stroke_to_backing(self, backing: QPixmap, points: list[QPointF]) -> None:
        painter = QPainter(backing)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            pen = QPen(
                Qt.GlobalColor.black,
                2.0,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
            painter.setPen(pen)
            self._draw_points(painter, points)
        finally:
            painter.end()

    def _redraw_backings(self) -> None:
        self._backing_raw = QPixmap(self.size())
        self._backing_raw.fill(Qt.GlobalColor.white)
        for points in self._strokes:
            self._commit_stroke_to_backing(self._backing_raw, points)
        self._redraw_smooth_backing()

    def _redraw_smooth_backing(self) -> None:
        self._backing_smooth = QPixmap(self.size())
        self._backing_smooth.fill(Qt.GlobalColor.white)
        for stroke_id in self._stroke_ids:
            self._append_smoothed_stroke(stroke_id)

    def _append_smoothed_stroke(self, stroke_id: int) -> None:
        qpoints = self._get_smoothed_points(stroke_id)
        if not qpoints:
            return
        self._smoothed_points[stroke_id] = qpoints
        self._commit_stroke_to_backing(self._backing_smooth, qpoints)
        self._maybe_snapshot_smooth()

    def _resize_backing(self, backing: QPixmap) -> QPixmap:
        new_backing = QPixmap(self.size())
        new_backing.fill(Qt.GlobalColor.white)
        painter = QPainter(new_backing)
        try:
            painter.drawPixmap(0, 0, backing)
        finally:
            painter.end()
        return new_backing

    def _get_smoothed_points(self, stroke_id: int) -> list[QPointF]:
        if stroke_id in self._smoothed_points:
            return self._smoothed_points[stroke_id]
        points = self._store.stroke_points(
            stroke_id,
            attr_x="x_smooth",
            attr_y="y_smooth",
        )
        if len(points) < 2:
            points = self._store.stroke_points(stroke_id, attr_x="x", attr_y="y")
        if len(points) < 2:
            return []
        return [QPointF(x, y) for _, x, y in points]

    def _maybe_snapshot_raw(self) -> None:
        count = len(self._stroke_ids)
        if count == 0 or count % self._snapshot_interval != 0:
            return
        self._raw_snapshots.append((count, self._backing_raw.copy()))

    def _maybe_snapshot_smooth(self) -> None:
        count = len(self._stroke_ids)
        if count == 0 or count % self._snapshot_interval != 0:
            return
        self._smooth_snapshots.append((count, self._backing_smooth.copy()))

    def _rebuild_backings_from_snapshots(self) -> None:
        self._backing_raw, start_idx = self._restore_snapshot(
            self._raw_snapshots, self._backing_raw
        )
        for points in self._strokes[start_idx:]:
            self._commit_stroke_to_backing(self._backing_raw, points)

        self._backing_smooth, start_idx = self._restore_snapshot(
            self._smooth_snapshots, self._backing_smooth
        )
        for stroke_id in self._stroke_ids[start_idx:]:
            qpoints = self._get_smoothed_points(stroke_id)
            if qpoints:
                self._commit_stroke_to_backing(self._backing_smooth, qpoints)

    def _restore_snapshot(
        self,
        snapshots: list[tuple[int, QPixmap]],
        fallback: QPixmap,
    ) -> tuple[QPixmap, int]:
        count = len(self._stroke_ids)
        if not snapshots:
            return self._blank_backing(), 0
        # Find the latest snapshot <= current stroke count
        for snap_count, snap in reversed(snapshots):
            if snap_count <= count:
                return snap.copy(), snap_count
        return self._blank_backing(), 0

    def _blank_backing(self) -> QPixmap:
        backing = QPixmap(self.size())
        backing.fill(Qt.GlobalColor.white)
        return backing
