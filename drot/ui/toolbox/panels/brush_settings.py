from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QComboBox, QGroupBox, QLabel, QVBoxLayout, QWidget


def build_brush_settings_panel(ctx) -> QWidget:
    box = QGroupBox("Brush Settings")
    layout = QVBoxLayout(box)

    smooth_toggle = QCheckBox("Smoothing")
    smooth_toggle.setChecked(ctx.doc.tool_config.smoothing_enabled)

    window_select = QComboBox()
    for window in [3, 5, 9, 13]:
        window_select.addItem(str(window))
    window_select.setCurrentText(str(ctx.doc.tool_config.smoothing_window))

    def _on_toggle(state: bool) -> None:
        ctx.doc.tool_config.smoothing_enabled = state
        ctx.view.refresh_pipeline()
        ctx.view._rebuild_scene()

    def _on_window(text: str) -> None:
        try:
            ctx.doc.tool_config.smoothing_window = int(text)
        except ValueError:
            return
        ctx.view.refresh_pipeline()
        ctx.view._rebuild_scene()

    smooth_toggle.toggled.connect(_on_toggle)
    window_select.currentTextChanged.connect(_on_window)

    layout.addWidget(smooth_toggle)
    layout.addWidget(QLabel("Smoothing window"))
    layout.addWidget(window_select)
    return box


def is_visible(ctx) -> bool:
    return True
