from __future__ import annotations

from drot.pipeline.types import PipelineContext


def resample_op(ctx: PipelineContext, stroke, data: dict) -> dict:
    points = data.get("points")
    if points is None:
        points = [(s.x, s.y) for s in stroke.samples]
    step = float(ctx.params.get("resample_step", 1.5))
    if step <= 0.0 or len(points) < 2:
        data["points"] = points
        return data
    resampled = [points[0]]
    acc = 0.0
    for i in range(1, len(points)):
        x0, y0 = points[i - 1]
        x1, y1 = points[i]
        dx = x1 - x0
        dy = y1 - y0
        dist = (dx * dx + dy * dy) ** 0.5
        if dist == 0.0:
            continue
        acc += dist
        if acc >= step:
            resampled.append((x1, y1))
            acc = 0.0
    data["points"] = resampled
    return data
