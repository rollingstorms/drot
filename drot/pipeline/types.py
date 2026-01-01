from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from drot.doc.document import StrokeModel


@dataclass
class PipelineContext:
    lane: str
    brush_id: str
    params: dict[str, Any]


PipelineOp = Callable[[PipelineContext, StrokeModel, dict[str, Any]], dict[str, Any]]
