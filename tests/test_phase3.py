from __future__ import annotations

from drot.doc.commands import ModifyStrokeStyle
from drot.doc.document import Document, StrokeModel
from drot.doc.history import History
from PySide6.QtWidgets import QApplication

from drot.core.models import Sample
from drot.doc.commands import AddStroke
from drot.ui.view_graphics import DrotViewGraphics


def test_modify_stroke_style_updates_doc() -> None:
    doc = Document()
    stroke = StrokeModel(id=1, samples=[])
    doc.add_stroke(stroke)
    history = History(doc)
    cmd = ModifyStrokeStyle(1, {"width": 5.0})
    history.apply(cmd)
    assert doc.get_stroke(1).style.width == 5.0


def _get_app() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_lasso_selects_item() -> None:
    app = _get_app()
    view = DrotViewGraphics()
    view.show()
    app.processEvents()
    stroke = StrokeModel(
        id=1,
        samples=[
            Sample(t=0.0, x=10.0, y=10.0, dx=0.0, dy=0.0, speed=0.0),
            Sample(t=1.0, x=12.0, y=12.0, dx=2.0, dy=2.0, speed=2.8),
        ],
    )
    view._doc.add_stroke(stroke)
    view._renderer.apply(AddStroke(stroke))
    ids = view.lasso_select([(0.0, 0.0), (20.0, 0.0), (20.0, 20.0), (0.0, 20.0)])
    assert 1 in ids
