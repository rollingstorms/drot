from __future__ import annotations

from drot.doc.document import Document
from drot.pipeline.engine import PipelineEngine


def export_svg(path: str, doc: Document, pipeline: PipelineEngine) -> None:
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600">',
    ]
    for stroke in doc.strokes_in_order():
        view_data = pipeline.run_view("pencil", stroke)
        points = view_data.get("render_points") or stroke.render_points()
        if len(points) < 2:
            continue
        d = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in points)
        lines.append(f'<path d="{d}" fill="none" stroke="black" stroke-width="2"/>')
    lines.append("</svg>")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
