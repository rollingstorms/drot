from __future__ import annotations

import time

from drot.doc.document import Document, StrokeModel
from drot.core.models import Sample
from drot.pipeline.engine import PipelineEngine
from drot.pipeline.registry import pencil_recipe


def bench_strokes(count: int = 1000) -> dict[str, float]:
    doc = Document()
    engine = PipelineEngine()
    engine.register(pencil_recipe())

    start = time.perf_counter()
    for i in range(count):
        samples = [
            Sample(t=0.0, x=0.0, y=0.0, dx=0.0, dy=0.0, speed=0.0),
            Sample(t=1.0, x=10.0, y=5.0, dx=10.0, dy=5.0, speed=11.0),
        ]
        stroke = StrokeModel(id=i + 1, samples=samples)
        data = engine.run_commit("pencil", stroke)
        stroke.derived.update(data)
        doc.add_stroke(stroke)
    elapsed = time.perf_counter() - start
    return {"strokes": count, "seconds": elapsed}


if __name__ == "__main__":
    print(bench_strokes(1000))
