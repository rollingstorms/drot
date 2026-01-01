from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from drot.ui.toolbox.registry import ToolboxRegistry
from drot.ui.toolbox.state import ToolboxState


class ToolboxOverlay(QFrame):
    def __init__(self, registry: ToolboxRegistry, ctx_provider) -> None:
        super().__init__()
        self._registry = registry
        self._ctx_provider = ctx_provider
        self.state = ToolboxState(open=False, pinned=False)

        self.setWindowFlags(Qt.Tool)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet("background: rgba(250, 250, 250, 0.95);")
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self._root = QVBoxLayout(self)
        self._title = QLabel("Toolbox")
        self._root.addWidget(self._title)
        self._content = QHBoxLayout()
        self._root.addLayout(self._content)

    def refresh(self) -> None:
        while self._content.count():
            item = self._content.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        ctx = self._ctx_provider()
        for panel in self._registry.list():
            if not panel.when(ctx):
                continue
            widget = panel.build_widget(ctx)
            self._content.addWidget(widget)

    def show_overlay(self) -> None:
        self.state.open = True
        self.refresh()
        if self.parent():
            self.setGeometry(self.parent().geometry())
        self.show()
        self.raise_()
        self.activateWindow()

    def hide_overlay(self) -> None:
        if self.state.pinned:
            return
        self.state.open = False
        self.hide()
