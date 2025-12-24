from __future__ import annotations

from typing import Optional

from drot.core.models import Sample


class GroggyBridge:
    def __init__(self) -> None:
        self._graph = None
        self._last_node_by_stroke: dict[int, int] = {}
        self._last_sample_by_stroke: dict[int, Sample] = {}

    def _ensure_graph(self):
        if self._graph is not None:
            return self._graph
        try:
            import groggy as gr
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "Groggy is not installed. Install it from ../groggy/python-groggy."
            ) from exc
        self._graph = gr.Graph()
        return self._graph

    @property
    def graph(self):
        return self._ensure_graph()

    def add_sample(self, sample: Sample, stroke_id: int) -> int:
        graph = self._ensure_graph()
        node_id = graph.add_node(**sample.as_dict(), stroke_id=stroke_id)
        prev_id = self._last_node_by_stroke.get(stroke_id)
        prev_sample = self._last_sample_by_stroke.get(stroke_id)
        if prev_id is not None and prev_sample is not None:
            dt = sample.t - prev_sample.t
            distance = (sample.dx * sample.dx + sample.dy * sample.dy) ** 0.5
            graph.add_edge(prev_id, node_id, weight=distance, dt=dt)
        self._last_node_by_stroke[stroke_id] = node_id
        self._last_sample_by_stroke[stroke_id] = sample
        return node_id

    def reset_stroke(self, stroke_id: int) -> None:
        self._last_node_by_stroke.pop(stroke_id, None)
        self._last_sample_by_stroke.pop(stroke_id, None)

    def smooth_stroke(self, stroke_id: int, iterations: int = 3) -> None:
        """
        Placeholder for Groggy-native smoothing.

        Intended approach: build a Groggy builder algorithm that averages
        positional attributes over temporal neighbors for a given stroke
        subgraph, then attach smoothed attrs (e.g., x_smooth, y_smooth).
        """
        raise NotImplementedError("Groggy smoothing pipeline not wired yet.")
