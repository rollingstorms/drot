from __future__ import annotations

from drot.pipeline.types import PipelineContext


def project_path_op(ctx: PipelineContext, stroke, data: dict) -> dict:
    points = data.get("points")
    if points is None:
        points = [(s.x, s.y) for s in stroke.samples]
    data["render_points"] = points
    return data
