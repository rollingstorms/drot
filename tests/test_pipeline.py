from __future__ import annotations

from drot.core.models import Sample
from drot.doc.document import StrokeModel
from drot.pipeline.engine import PipelineEngine
from drot.pipeline.registry import pencil_recipe


def test_pipeline_commit_outputs_bbox_and_render_points() -> None:
    engine = PipelineEngine()
    engine.register(pencil_recipe(smooth_window=3, resample_step=1.0))
    samples = [
        Sample(t=0.0, x=0.0, y=0.0, dx=0.0, dy=0.0, speed=0.0),
        Sample(t=1.0, x=10.0, y=5.0, dx=10.0, dy=5.0, speed=11.0),
    ]
    stroke = StrokeModel(id=1, samples=samples)
    data = engine.run_commit("pencil", stroke)
    assert "bbox" in data
    assert "render_points" in data


def test_pipeline_cache_key_stable() -> None:
    engine = PipelineEngine()
    engine.register(pencil_recipe())
    samples = [Sample(t=0.0, x=1.0, y=2.0, dx=0.0, dy=0.0, speed=0.0)]
    stroke = StrokeModel(id=1, samples=samples)
    data1 = engine.run_commit("pencil", stroke)
    data2 = engine.run_commit("pencil", stroke)
    assert data1 is data2
    assert engine.cache_size() == 1
