from __future__ import annotations

from PySide6.QtWidgets import QGroupBox, QPushButton, QVBoxLayout, QWidget


def build_quick_actions_panel(ctx) -> QWidget:
    box = QGroupBox("Quick Actions")
    layout = QVBoxLayout(box)
    undo = QPushButton("Undo")
    redo = QPushButton("Redo")
    save = QPushButton("Save")
    undo.clicked.connect(lambda: ctx.view.dispatcher.execute("edit.undo", ctx))
    redo.clicked.connect(lambda: ctx.view.dispatcher.execute("edit.redo", ctx))
    save.clicked.connect(lambda: ctx.view.dispatcher.execute("file.save", ctx))
    layout.addWidget(undo)
    layout.addWidget(redo)
    layout.addWidget(save)
    return box


def is_visible(ctx) -> bool:
    return True
