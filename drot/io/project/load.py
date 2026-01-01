from __future__ import annotations

import json
from pathlib import Path

from drot.core.models import Sample
from drot.doc.document import Document, StrokeModel, StrokeStyle


def load_project(path: str | Path) -> Document:
    path = Path(path)
    doc_data = json.loads((path / "doc.json").read_text(encoding="utf-8"))
    doc = Document()
    for stroke_data in doc_data.get("strokes", []):
        samples = [
            Sample(
                t=s["t"],
                x=s["x"],
                y=s["y"],
                dx=s["dx"],
                dy=s["dy"],
                speed=s["speed"],
                pressure=s.get("pressure"),
            )
            for s in stroke_data.get("samples", [])
        ]
        style_data = stroke_data.get("style", {})
        style = StrokeStyle(
            color=style_data.get("color", "black"),
            width=style_data.get("width", 2.0),
            opacity=style_data.get("opacity", 1.0),
        )
        stroke = StrokeModel(id=stroke_data["id"], samples=samples, style=style)
        doc.add_stroke(stroke)
    return doc
