from __future__ import annotations

from drot.ui.view_graphics import DrotViewGraphics


def test_renderer_backend_switch() -> None:
    view = DrotViewGraphics()
    view.set_renderer_backend("gpu")
    assert view._renderer_backend == "gpu"
    view.set_renderer_backend("cpu")
    assert view._renderer_backend == "cpu"
