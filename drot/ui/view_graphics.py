from __future__ import annotations

import time
from typing import Optional

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPainter, QPainterPath, QPen, QTransform
from PySide6.QtWidgets import QGraphicsPathItem, QGraphicsScene, QGraphicsView, QFileDialog

from drot.commands.builtins import register_builtin_commands
from drot.config import load_config
from drot.commands.dispatcher import CommandDispatcher
from drot.commands.registry import CommandRegistry
from drot.commands.types import CommandContext
from drot.core.capture import DrotRecorder
from drot.core.store import DrotStore
from drot.doc.commands import AddStroke, DeleteStroke, ModifyStrokeStyle
from drot.doc.document import Document, StrokeModel
from drot.doc.history import History
from drot.keymap.defaults import load_default_keymap
from drot.keymap.loader import load_user_keymap
from drot.keymap.registry import KeymapRegistry
from drot.render.renderer_qgraphics import QGraphicsRenderer
from drot.render.backend_gpu import GPUBackend
from drot.pipeline.engine import PipelineEngine
from drot.pipeline.registry import pencil_recipe
from drot.render.lod import select_lod
from drot.ui.toolbox.overlay import ToolboxOverlay
from drot.ui.toolbox.registry import ToolboxRegistry, ToolboxPanelSpec
from drot.ui.toolbox.panels.brush_settings import (
    build_brush_settings_panel,
    is_visible as brush_visible,
)
from drot.ui.toolbox.panels.quick_actions import build_quick_actions_panel, is_visible as quick_visible
from drot.ui.toolbox.panels.selection import build_selection_panel, is_visible as selection_visible
from drot.ui.toolbox.panels.tools import build_tools_panel, is_visible as tools_visible
from drot.io.project.save import save_project
from drot.io.project.load import load_project
from drot.io.exporters.png import export_png
from drot.io.exporters.svg import export_svg
from drot.io.importers.svg import import_svg
from drot.store.adapter import StoreAdapter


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
        self._store_adapter = StoreAdapter(self._store)
        self._last_flush = 0.0

        self._config = load_config()
        self._doc = Document()
        self._history = History(self._doc)
        self._renderer = QGraphicsRenderer(scene)
        self._renderer_backend = "cpu"
        self._pipeline = PipelineEngine()
        self._doc.tool_config.smoothing_window = self._config.brush.smooth_window
        self._pipeline.register(
            pencil_recipe(
                smooth_window=(
                    self._doc.tool_config.smoothing_window
                    if self._doc.tool_config.smoothing_enabled
                    else 1
                ),
                resample_step=self._config.brush.resample_step,
            )
        )
        self._command_registry = CommandRegistry()
        register_builtin_commands(self._command_registry)
        self._dispatcher = CommandDispatcher(self._command_registry)
        self._keymap = KeymapRegistry()
        load_default_keymap(self._keymap)
        load_user_keymap(self._keymap)
        self._toolbox_registry = ToolboxRegistry()
        self._toolbox_registry.register(
            ToolboxPanelSpec(
                id="toolbox.tools",
                title="Tools",
                order=10,
                when=tools_visible,
                build_widget=build_tools_panel,
            )
        )
        self._toolbox_registry.register(
            ToolboxPanelSpec(
                id="toolbox.quick_actions",
                title="Quick Actions",
                order=20,
                when=quick_visible,
                build_widget=build_quick_actions_panel,
            )
        )
        self._toolbox_registry.register(
            ToolboxPanelSpec(
                id="toolbox.brush_settings",
                title="Brush Settings",
                order=25,
                when=brush_visible,
                build_widget=build_brush_settings_panel,
            )
        )
        self._toolbox_registry.register(
            ToolboxPanelSpec(
                id="toolbox.selection",
                title="Selection",
                order=30,
                when=selection_visible,
                build_widget=build_selection_panel,
            )
        )
        self._toolbox = ToolboxOverlay(self._toolbox_registry, self.command_context)
        self._session: dict[str, str] = {}

        self._recorder = DrotRecorder(store=None)
        self._draft_points: list[tuple[float, float]] = []
        self._filtered_samples: list = []
        self._last_kept_point: tuple[float, float] | None = None
        self._min_dist_slow = 3.0
        self._min_dist_medium = 2.0
        self._min_dist_fast = 1.0
        self._min_dist_very_fast = 0.5
        self._smooth_windows = [3, 5, 9, 13]
        self._smooth_index = (
            self._smooth_windows.index(self._doc.tool_config.smoothing_window)
            if self._doc.tool_config.smoothing_window in self._smooth_windows
            else 1
        )
        self._doc.tool_config.smoothing_enabled = True
        self._doc.tool_config.smoothing_window = self._smooth_windows[self._smooth_index]
        self._current_lod = select_lod(1.0)
        self._tool_mode = "brush"
        self._lasso_points: list[tuple[float, float]] = []
        self._lasso_item: QGraphicsPathItem | None = None

    @property
    def store(self) -> DrotStore:
        return self._store

    @property
    def command_registry(self) -> CommandRegistry:
        return self._command_registry

    @property
    def dispatcher(self) -> CommandDispatcher:
        return self._dispatcher

    def command_context(self) -> CommandContext:
        return self._command_context()

    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            if self._tool_mode == "select" and event.button() == Qt.MouseButton.RightButton:
                self._start_lasso(event)
                return
            return
        if self._tool_mode == "select":
            super().mousePressEvent(event)
            return
        self._draft_points = []
        self._filtered_samples = []
        self._last_kept_point = None
        self._recorder.start_stroke()
        self._handle_sample(event)

    def mouseMoveEvent(self, event) -> None:
        if self._tool_mode == "select" and self._lasso_points:
            self._update_lasso(event)
            return
        if self._tool_mode == "select":
            super().mouseMoveEvent(event)
            return
        if self._recorder.current is None:
            return
        self._handle_sample(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            if self._tool_mode == "select" and event.button() == Qt.MouseButton.RightButton:
                self._finish_lasso()
                return
            return
        if self._tool_mode == "select":
            super().mouseReleaseEvent(event)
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
        stroke_model = StrokeModel(
            id=stroke_id,
            samples=samples,
        )
        commit = self._pipeline.run_commit("pencil", stroke_model)
        stroke_model.derived.update(commit)
        if self._doc.tool_config.smoothing_enabled:
            stroke_model.smoothed_points = commit.get("points")
            stroke_model.derived["render_points"] = commit.get("points")
        else:
            view_data = self._pipeline.run_view("pencil", stroke_model)
            stroke_model.derived["render_points"] = view_data.get(
                "render_points", stroke_model.render_points()
            )
        self._history.apply(AddStroke(stroke_model))
        self._renderer.apply(AddStroke(stroke_model))
        self._renderer.clear_draft()
        self._store_adapter.apply(AddStroke(stroke_model))

    def keyPressEvent(self, event) -> None:
        binding = self._keymap.resolve(event)
        if binding is not None:
            ctx = self._command_context()
            if self._dispatcher.execute(binding.command_id, ctx, binding.args):
                return
        if event.key() == Qt.Key.Key_Tab:
            self._toolbox.show_overlay()
            return
        if event.key() == Qt.Key.Key_S:
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                self._smooth_index = (self._smooth_index + 1) % len(self._smooth_windows)
                self._doc.tool_config.smoothing_window = self._smooth_windows[self._smooth_index]
                self._refresh_pipeline_recipe()
                self._refresh_render_points(force_commit=True)
            else:
                self._doc.tool_config.smoothing_enabled = (
                    not self._doc.tool_config.smoothing_enabled
                )
                self._refresh_pipeline_recipe()
                self._refresh_render_points()
            return
        super().keyPressEvent(event)

    def keyReleaseEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_Tab:
            self._toolbox.hide_overlay()
            return
        super().keyReleaseEvent(event)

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

    def delete_selection(self) -> None:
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

    def adjust_selection_width(self, delta: float) -> None:
        items = self.scene().selectedItems()
        if not items:
            return
        for item in items:
            stroke_id = item.data(0)
            if stroke_id is None:
                continue
            stroke = self._doc.get_stroke(stroke_id)
            new_width = max(0.5, stroke.style.width + delta)
            command = ModifyStrokeStyle(stroke_id, {"width": new_width})
            self._history.apply(command)
            self._apply_command(command)

    def _rebuild_scene(self) -> None:
        self.scene().clear()
        self._renderer = QGraphicsRenderer(self.scene())
        self._update_view_key()
        self._current_lod = select_lod(self.transform().m11())
        for stroke in self._doc.strokes_in_order():
            render_points = self._compute_render_points(stroke, force_commit=False)
            stroke.derived["render_points"] = render_points
            self._renderer.apply(AddStroke(stroke))

    def _apply_command(self, command) -> None:
        self._renderer.apply(command)
        self._store_adapter.apply(command)
        self._maybe_flush_store()

    def _command_context(self) -> CommandContext:
        return CommandContext(
            doc=self._doc,
            history=self._history,
            renderer=self._renderer,
            store=self._store,
            view=self,
            apply_command=self._apply_command,
            session=self._session,
        )

    def save_project_as(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Save Project")
        if not path:
            return
        self._session["save_path"] = path
        self.save_project(path)

    def save_project(self, path: str) -> None:
        save_project(path, self._doc)
        self._store_adapter.flush()
        self._store.save_bundle(path + "/store.bundle")

    def _maybe_flush_store(self) -> None:
        now = time.perf_counter()
        if now - self._last_flush > self._config.store_flush_seconds:
            self._store_adapter.flush()
            self._last_flush = now

    def open_project(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Open Project")
        if not path:
            return
        self._session["save_path"] = path
        doc = load_project(path)
        self._load_document(doc)

    def export_png(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export PNG", filter="PNG (*.png)")
        if not path:
            return
        export_png(path, self._doc, self._pipeline)

    def export_svg(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export SVG", filter="SVG (*.svg)")
        if not path:
            return
        export_svg(path, self._doc, self._pipeline)

    def import_svg(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Import SVG", filter="SVG (*.svg)")
        if not path:
            return
        strokes = import_svg(path)
        for stroke in strokes:
            stroke.id = self._doc.next_stroke_id()
            commit = self._pipeline.run_commit("pencil", stroke)
            stroke.derived.update(commit)
            if self._doc.tool_config.smoothing_enabled:
                stroke.smoothed_points = commit.get("points")
                stroke.derived["render_points"] = commit.get("points")
            else:
                view_data = self._pipeline.run_view("pencil", stroke)
                stroke.derived["render_points"] = view_data.get(
                    "render_points", stroke.render_points()
                )
            self._history.apply(AddStroke(stroke))
            self._apply_command(AddStroke(stroke))

    def _load_document(self, doc: Document) -> None:
        self._doc = doc
        self._history = History(self._doc)
        self._rebuild_scene()
        try:
            import groggy as gr
        except ModuleNotFoundError:
            return
        self._store = DrotStore(graph=gr.Graph())
        self._store_adapter = StoreAdapter(self._store)
        for stroke in self._doc.strokes_in_order():
            self._store_adapter.apply(AddStroke(stroke))

    def set_tool_mode(self, mode: str) -> None:
        self._tool_mode = mode
        if mode == "select":
            self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        else:
            self.setDragMode(QGraphicsView.DragMode.NoDrag)

    def set_renderer_backend(self, backend: str) -> None:
        if backend == self._renderer_backend:
            return
        self._renderer_backend = backend
        if backend == "gpu":
            self._renderer = GPUBackend()
        else:
            self._renderer = QGraphicsRenderer(self.scene())
        self._rebuild_scene()

    def lasso_select(self, points: list[tuple[float, float]]) -> list[int]:
        path = QPainterPath()
        if points:
            x0, y0 = points[0]
            path.moveTo(x0, y0)
            for x, y in points[1:]:
                path.lineTo(x, y)
            path.closeSubpath()
        items = self.scene().items(path, Qt.ItemSelectionMode.IntersectsItemShape)
        ids: list[int] = []
        for item in items:
            stroke_id = item.data(0)
            if stroke_id is not None:
                item.setSelected(True)
                ids.append(stroke_id)
        return ids

    def _start_lasso(self, event) -> None:
        self._lasso_points = []
        self._lasso_item = QGraphicsPathItem()
        pen = QPen(Qt.GlobalColor.black, 1.0, Qt.PenStyle.DashLine)
        self._lasso_item.setPen(pen)
        self.scene().addItem(self._lasso_item)
        self._update_lasso(event)

    def _update_lasso(self, event) -> None:
        pos = event.position().toPoint()
        scene_pos = self.mapToScene(pos)
        self._lasso_points.append((scene_pos.x(), scene_pos.y()))
        path = QPainterPath()
        if self._lasso_points:
            x0, y0 = self._lasso_points[0]
            path.moveTo(x0, y0)
            for x, y in self._lasso_points[1:]:
                path.lineTo(x, y)
        if self._lasso_item is not None:
            self._lasso_item.setPath(path)

    def _finish_lasso(self) -> None:
        if not self._lasso_points:
            return
        self.lasso_select(self._lasso_points)
        if self._lasso_item is not None:
            self.scene().removeItem(self._lasso_item)
            self._lasso_item = None
        self._lasso_points = []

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

    def wheelEvent(self, event) -> None:
        if event.angleDelta().y() > 0:
            scale = self._config.zoom_step
        else:
            scale = 1.0 / self._config.zoom_step
        self.scale(scale, scale)
        self._maybe_update_view_lod()
        super().wheelEvent(event)

    def refresh_pipeline(self) -> None:
        self._refresh_pipeline_recipe()

    def _refresh_pipeline_recipe(self) -> None:
        window = (
            self._doc.tool_config.smoothing_window
            if self._doc.tool_config.smoothing_enabled
            else 1
        )
        self._pipeline.register(
            pencil_recipe(
                smooth_window=window,
                resample_step=self._config.brush.resample_step,
            )
        )

    def _compute_render_points(self, stroke: StrokeModel, force_commit: bool) -> list[tuple]:
        if self._doc.tool_config.smoothing_enabled:
            if force_commit or not stroke.smoothed_points:
                commit = self._pipeline.run_commit("pencil", stroke)
                stroke.derived.update(commit)
                stroke.smoothed_points = commit.get("points")
            return stroke.smoothed_points or stroke.render_points()
        view_data = self._pipeline.run_view("pencil", stroke)
        return view_data.get("render_points", stroke.render_points())

    def _refresh_render_points(self, force_commit: bool = False) -> None:
        self._update_view_key()
        for stroke in self._doc.strokes_in_order():
            render_points = self._compute_render_points(stroke, force_commit=force_commit)
            stroke.derived["render_points"] = render_points
            if self._renderer.has_stroke(stroke.id):
                self._renderer.update_stroke_geometry(stroke.id, render_points)
            else:
                self._renderer.apply(AddStroke(stroke))

    def _update_view_key(self) -> None:
        zoom = self.transform().m11()
        lod = select_lod(zoom)
        if "pencil" in self._pipeline._recipes:
            self._pipeline._recipes["pencil"].params["view_key"] = (round(zoom, 2), lod)

    def _maybe_update_view_lod(self) -> None:
        zoom = self.transform().m11()
        lod = select_lod(zoom)
        self._update_view_key()
        if lod == self._current_lod:
            return
        self._current_lod = lod
        if not self._doc.tool_config.smoothing_enabled:
            self._refresh_render_points()
