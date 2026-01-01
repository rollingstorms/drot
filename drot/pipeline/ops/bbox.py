from __future__ import annotations

from drot.pipeline.types import PipelineContext


def bbox_op(ctx: PipelineContext, stroke, data: dict) -> dict:
    points = data.get("points")
    if points is None:
        points = [(s.x, s.y) for s in stroke.samples]
    if not points:
        data["bbox"] = None
        return data
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    data["bbox"] = (min(xs), min(ys), max(xs), max(ys))
    return data
