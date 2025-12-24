from __future__ import annotations

import time
from typing import Optional

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QGraphicsScene, QGraphicsView

from drot.core.capture import DrotRecorder
from drot.core.store import DrotStore
from drot.doc.commands import AddStroke, DeleteStroke
from drot.doc.document import Document, StrokeModel
from drot.doc.history import History
from drot.render.renderer_qgraphics import QGraphicsRenderer
from drot.render.stroke_geom import smooth_points


class DrotViewGraphics(QGraphicsView):
    def __init__(self, parent: Optional[QGraphicsView] = None) -> None:
        scene = QGraphicsScene()
        super().__init__(scene, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.viewport().setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setScene(scene)

        try:
            import groggy as gr
        except ModuleNotFoundError as exc:
            raise RuntimeError("Groggy is required. Install it via pip.") from exc
        self._store = DrotStore(graph=gr.Graph())

        self._doc = Document()
        self._history = History(self._doc)
        self._renderer = QGraphicsRenderer(scene)

        self._recorder = DrotRecorder(store=None)
        self._draft_points: list[tuple[float, float]] = []
        self._filtered_samples: list = []
        self._last_kept_point: tuple[float, float] | None = None
        self._min_dist_slow = 3.0
        self._min_dist_medium = 2.0
        self._min_dist_fast = 1.0
        self._min_dist_very_fast = 0.5
        self._smooth_windows = [3, 5, 9, 13]
        self._smooth_index = 1
        self._doc.tool_config.smoothing_enabled = True
        self._doc.tool_config.smoothing_window = self._smooth_windows[self._smooth_index]

    @property
    def store(self) -> DrotStore:
        return self._store

    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self._draft_points = []
        self._filtered_samples = []
        self._last_kept_point = None
        self._recorder.start_stroke()
        self._handle_sample(event)

    def mouseMoveEvent(self, event) -> None:
        if self._recorder.current is None:
            return
        self._handle_sample(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self._handle_sample(event)
        stroke = self._recorder.current
        self._recorder.end_stroke()
        if stroke is None:
            self._renderer.clear_draft()
            return
        stroke_id = self._doc.next_stroke_id()
        samples = self._filtered_samples if self._filtered_samples else stroke.samples
        raw_points = [(s.x, s.y) for s in samples]
        window = self._smooth_windows[self._smooth_index]
        smoothed = smooth_points(raw_points, window=window)
        stroke_model = StrokeModel(
            id=stroke_id,
            samples=samples,
            smoothed_points=smoothed if self._doc.tool_config.smoothing_enabled else None,
        )
        self._history.apply(AddStroke(stroke_model))
        self._renderer.apply(AddStroke(stroke_model))
        self._renderer.clear_draft()
        self._store.add_stroke_samples(stroke_id, samples)

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_Z and (
            event.modifiers() & Qt.KeyboardModifier.ControlModifier
            or event.modifiers() & Qt.KeyboardModifier.MetaModifier
            or event.modifiers() == Qt.KeyboardModifier.NoModifier
        ):
            command = self._history.undo()
            if command is not None:
                self._apply_command(command)
            return
        if event.key() == Qt.Key.Key_Y and (
            event.modifiers() & Qt.KeyboardModifier.ControlModifier
            or event.modifiers() & Qt.KeyboardModifier.MetaModifier
        ):
            command = self._history.redo()
            if command is not None:
                self._apply_command(command)
            return
        if event.key() == Qt.Key.Key_S:
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                self._smooth_index = (self._smooth_index + 1) % len(self._smooth_windows)
                self._doc.tool_config.smoothing_window = self._smooth_windows[self._smooth_index]
            else:
                self._doc.tool_config.smoothing_enabled = (
                    not self._doc.tool_config.smoothing_enabled
                )
            self._rebuild_scene()
            return
        if event.key() in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
            self._delete_selection()
            return
        super().keyPressEvent(event)

    def _handle_sample(self, event) -> None:
        pos = event.position().toPoint()
        scene_pos = self.mapToScene(pos)
        point = QPointF(scene_pos.x(), scene_pos.y())
        t = time.perf_counter()
        sample = self._recorder.record_sample(t=t, x=point.x(), y=point.y())

        min_dist = self._min_dist_for_speed(sample.speed)
        if self._last_kept_point is None:
            self._append_point(sample)
        else:
            last_x, last_y = self._last_kept_point
            dx = sample.x - last_x
            dy = sample.y - last_y
            if (dx * dx + dy * dy) ** 0.5 >= min_dist:
                self._append_point(sample)
        self._renderer.update_draft(self._draft_points)

    def resizeEvent(self, event) -> None:
        self.setSceneRect(self.viewport().rect())
        super().resizeEvent(event)

    def _delete_selection(self) -> None:
        items = self.scene().selectedItems()
        if not items:
            return
        for item in items:
            stroke_id = item.data(0)
            if stroke_id is None:
                continue
            command = DeleteStroke(stroke_id)
            self._history.apply(command)
            self._apply_command(command)

    def _rebuild_scene(self) -> None:
        self.scene().clear()
        self._renderer = QGraphicsRenderer(self.scene())
        for stroke in self._doc.strokes_in_order():
            if self._doc.tool_config.smoothing_enabled:
                self._renderer.apply(AddStroke(stroke))
            else:
                raw_only = StrokeModel(id=stroke.id, samples=stroke.samples)
                self._renderer.apply(AddStroke(raw_only))

    def _apply_command(self, command) -> None:
        self._renderer.apply(command)
        if isinstance(command, DeleteStroke):
            self._store.delete_stroke(command.stroke_id, defer=True)
        if isinstance(command, AddStroke):
            self._store.add_stroke_samples(command.stroke.id, command.stroke.samples)

    def _append_point(self, sample) -> None:
        point = (sample.x, sample.y)
        self._draft_points.append(point)
        self._filtered_samples.append(sample)
        self._last_kept_point = point

    def _min_dist_for_speed(self, speed: float) -> float:
        if speed >= 8.0:
            return self._min_dist_very_fast
        if speed >= 4.0:
            return self._min_dist_fast
        if speed >= 2.0:
            return self._min_dist_medium
        return self._min_dist_slow
