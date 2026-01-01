from __future__ import annotations

from pathlib import Path

from drot.bench.runner import bench_strokes
from drot.core.models import Sample
from drot.doc.document import Document, StrokeModel
from drot.io.exporters.png import export_png
from drot.io.exporters.svg import export_svg
from drot.io.importers.svg import import_svg
from drot.pipeline.engine import PipelineEngine
from drot.pipeline.registry import pencil_recipe


def test_bench_runs_smoke() -> None:
    result = bench_strokes(10)
    assert result["strokes"] == 10
    assert result["seconds"] >= 0.0


def test_export_png_outputs_file(tmp_path: Path) -> None:
    doc = Document()
    doc.add_stroke(
        StrokeModel(
            id=1,
            samples=[Sample(t=0.0, x=10.0, y=10.0, dx=0.0, dy=0.0, speed=0.0)],
        )
    )
    engine = PipelineEngine()
    engine.register(pencil_recipe())
    out = tmp_path / "out.png"
    export_png(str(out), doc, engine)
    assert out.exists()


def test_export_svg_outputs_file(tmp_path: Path) -> None:
    doc = Document()
    doc.add_stroke(
        StrokeModel(
            id=1,
            samples=[Sample(t=0.0, x=10.0, y=10.0, dx=0.0, dy=0.0, speed=0.0)],
        )
    )
    engine = PipelineEngine()
    engine.register(pencil_recipe())
    out = tmp_path / "out.svg"
    export_svg(str(out), doc, engine)
    assert out.exists()


def test_import_svg_parses_path(tmp_path: Path) -> None:
    svg = tmp_path / "test.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg"><path d="M 0 0 L 10 10"/></svg>',
        encoding="utf-8",
    )
    strokes = import_svg(svg)
    assert len(strokes) == 1
    assert len(strokes[0].samples) >= 2
