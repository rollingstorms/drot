from __future__ import annotations

from drot.pipeline.engine import PipelineRecipe
from drot.pipeline.ops.bbox import bbox_op
from drot.pipeline.ops.project_path import project_path_op
from drot.pipeline.ops.resample import resample_op
from drot.pipeline.ops.smooth import smooth_op


def pencil_recipe(smooth_window: int = 5, resample_step: float = 1.5) -> PipelineRecipe:
    return PipelineRecipe(
        brush_id="pencil",
        commit_ops=[resample_op, smooth_op, bbox_op, project_path_op],
        view_ops=[resample_op, project_path_op],
        params={
            "resample_step": resample_step,
            "smooth_window": smooth_window,
        },
    )
