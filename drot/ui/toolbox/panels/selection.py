from __future__ import annotations

from PySide6.QtWidgets import QGroupBox, QLabel, QPushButton, QVBoxLayout, QWidget


def build_selection_panel(ctx) -> QWidget:
    box = QGroupBox("Selection")
    layout = QVBoxLayout(box)
    count = len(ctx.view.scene().selectedItems())
    layout.addWidget(QLabel(f"Selected: {count}"))
    delete_btn = QPushButton("Delete")
    delete_btn.clicked.connect(lambda: ctx.view.dispatcher.execute("stroke.delete_selection", ctx))
    thicker_btn = QPushButton("Thicker")
    thinner_btn = QPushButton("Thinner")
    thicker_btn.clicked.connect(lambda: ctx.view.dispatcher.execute("stroke.width_increase", ctx))
    thinner_btn.clicked.connect(lambda: ctx.view.dispatcher.execute("stroke.width_decrease", ctx))
    layout.addWidget(delete_btn)
    layout.addWidget(thicker_btn)
    layout.addWidget(thinner_btn)
    return box


def is_visible(ctx) -> bool:
    return len(ctx.view.scene().selectedItems()) > 0
