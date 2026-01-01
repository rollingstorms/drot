from __future__ import annotations

from PySide6.QtWidgets import QGroupBox, QPushButton, QVBoxLayout, QWidget


def build_tools_panel(ctx) -> QWidget:
    box = QGroupBox("Tools")
    layout = QVBoxLayout(box)
    buttons = [
        ("Brush", "tool.brush"),
        ("Select", "tool.select"),
        ("Eraser", "tool.eraser"),
    ]
    for label, command_id in buttons:
        btn = QPushButton(label)
        btn.clicked.connect(lambda _, cid=command_id: ctx.view.dispatcher.execute(cid, ctx))
        layout.addWidget(btn)
    return box


def is_visible(ctx) -> bool:
    return True
