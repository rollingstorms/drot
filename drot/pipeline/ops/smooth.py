from __future__ import annotations

from drot.pipeline.types import PipelineContext
from drot.render.stroke_geom import smooth_points


def smooth_op(ctx: PipelineContext, stroke, data: dict) -> dict:
    points = data.get("points")
    if points is None:
        points = [(s.x, s.y) for s in stroke.samples]
    window = int(ctx.params.get("smooth_window", 5))
    smoothed = smooth_points(points, window=window)
    data["points"] = smoothed
    return data
