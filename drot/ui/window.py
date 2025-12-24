from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMainWindow

from drot.ui.view_graphics import DrotViewGraphics


class DrotWindow(QMainWindow):
    def __init__(self, save_bundle_path: str | None = None) -> None:
        super().__init__()
        self.setWindowTitle("Drot")
        self.view = DrotViewGraphics(self)
        self.setCentralWidget(self.view)
        self._save_bundle_path = save_bundle_path
        self.view.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.view.setFocus()

    def keyPressEvent(self, event) -> None:
        self.view.keyPressEvent(event)

    def closeEvent(self, event) -> None:
        if self._save_bundle_path:
            try:
                self.view.store.save_bundle(self._save_bundle_path)
            except Exception as exc:
                print(f"Failed to save Groggy bundle: {exc}")
        super().closeEvent(event)
