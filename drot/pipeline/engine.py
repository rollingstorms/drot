from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from drot.doc.document import StrokeModel
from drot.pipeline.types import PipelineContext, PipelineOp


@dataclass
class PipelineRecipe:
    brush_id: str
    commit_ops: list[PipelineOp]
    view_ops: list[PipelineOp]
    params: dict[str, Any]


class PipelineEngine:
    def __init__(self) -> None:
        self._recipes: dict[str, PipelineRecipe] = {}
        self._cache: dict[tuple, dict[str, Any]] = {}

    def register(self, recipe: PipelineRecipe) -> None:
        self._recipes[recipe.brush_id] = recipe

    def run_commit(self, brush_id: str, stroke: StrokeModel) -> dict[str, Any]:
        return self._run(brush_id, stroke, lane="commit")

    def run_view(self, brush_id: str, stroke: StrokeModel) -> dict[str, Any]:
        return self._run(brush_id, stroke, lane="view")

    def cache_size(self) -> int:
        return len(self._cache)

    def clear_cache(self) -> None:
        self._cache.clear()

    def _run(self, brush_id: str, stroke: StrokeModel, lane: str) -> dict[str, Any]:
        recipe = self._recipes[brush_id]
        params = dict(recipe.params)
        cache_key = self._cache_key(lane, brush_id, stroke, params)
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached
        ctx = PipelineContext(lane=lane, brush_id=brush_id, params=params)
        data: dict[str, Any] = {}
        ops = recipe.commit_ops if lane == "commit" else recipe.view_ops
        for op in ops:
            data = op(ctx, stroke, data)
        self._cache[cache_key] = data
        return data

    def _cache_key(
        self,
        lane: str,
        brush_id: str,
        stroke: StrokeModel,
        params: dict[str, Any],
    ) -> tuple:
        params_key = tuple(sorted(params.items()))
        view_key = params.get("view_key")
        return (lane, brush_id, stroke.id, len(stroke.samples), params_key, view_key)
