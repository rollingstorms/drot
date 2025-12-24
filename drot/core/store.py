from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Optional


class DrotStore:
    """
    Owns the global Groggy graph (the drot net).
    Provides domain helpers for creating drots and linking them.
    """

    def __init__(self, graph: Any) -> None:
        self.g = graph
        self._last_node_by_stroke: dict[int, int] = {}
        self._stroke_nodes: dict[int, list[int]] = {}
        self._pending_delete_nodes: dict[int, list[int]] = {}
        self._deleted_strokes: set[int] = set()

    def begin_stroke(self, stroke_id: int) -> "StrokeRef":
        self._last_node_by_stroke.pop(stroke_id, None)
        return StrokeRef(store=self, stroke_id=stroke_id)

    def end_stroke(self, stroke_id: int) -> None:
        self._last_node_by_stroke.pop(stroke_id, None)

    def add_drot(
        self,
        *,
        stroke_id: int,
        t: float,
        x: float,
        y: float,
        dx: float,
        dy: float,
        speed: float,
        pressure: Optional[float] = None,
        **extra: Any,
    ) -> "DrotRef":
        attrs = dict(
            kind="drot",
            stroke_id=stroke_id,
            t=t,
            x=x,
            y=y,
            dx=dx,
            dy=dy,
            speed=speed,
            pressure=pressure,
            **extra,
        )
        node_id = self.g.add_node(**attrs)
        prev = self._last_node_by_stroke.get(stroke_id)
        if prev is not None:
            self.g.add_edge(prev, node_id, kind="time")
        self._last_node_by_stroke[stroke_id] = node_id
        return DrotRef(store=self, node_id=node_id)

    def add_stroke_samples(self, stroke_id: int, samples: list) -> None:
        if not samples:
            return
        node_ids = self.g.add_nodes(len(samples))
        attrs_by_node = {}
        for node_id, sample in zip(node_ids, samples):
            attrs_by_node[node_id] = {
                "kind": "drot",
                "stroke_id": stroke_id,
                "t": sample.t,
                "x": sample.x,
                "y": sample.y,
                "dx": sample.dx,
                "dy": sample.dy,
                "speed": sample.speed,
                "pressure": sample.pressure,
            }
        self.g.nodes.set_attrs(attrs_by_node)

        edges = []
        for idx in range(1, len(node_ids)):
            prev_id = node_ids[idx - 1]
            curr_id = node_ids[idx]
            edges.append((prev_id, curr_id))
            edges.append((curr_id, prev_id))
        if edges:
            if hasattr(self.g, "add_edges"):
                self.g.add_edges(edges)
            else:
                for src, dst in edges:
                    self.g.add_edge(src, dst)
        self._last_node_by_stroke[stroke_id] = node_ids[-1]
        self._stroke_nodes[stroke_id] = list(node_ids)
        self._deleted_strokes.discard(stroke_id)

    def get_drot(self, node_id: int) -> "DrotRef":
        return DrotRef(store=self, node_id=node_id)

    def stroke(self, stroke_id: int) -> "StrokeRef":
        return StrokeRef(store=self, stroke_id=stroke_id)

    def nodes_for_stroke(self, stroke_id: int) -> list[int]:
        if stroke_id in self._deleted_strokes:
            return []
        if stroke_id in self._stroke_nodes:
            return list(self._stroke_nodes[stroke_id])
        nodes_view = self.g.nodes[self.g.nodes["stroke_id"] == stroke_id]
        if hasattr(nodes_view, "nodes"):
            nodes_view = nodes_view.nodes
        try:
            return list(nodes_view.ids())
        except (IndexError, ValueError):
            # No nodes found for this stroke
            return []

    def stroke_subgraph(self, stroke_id: int):
        nodes_view = self.g.nodes[self.g.nodes["stroke_id"] == stroke_id]
        if hasattr(nodes_view, "all"):
            return nodes_view.all()
        return nodes_view

    def delete_stroke(self, stroke_id: int, defer: bool = False) -> None:
        """Remove all nodes belonging to a stroke from the graph."""
        node_ids = self._stroke_nodes.pop(stroke_id, None)
        if node_ids is None:
            node_ids = self.nodes_for_stroke(stroke_id)
        if not node_ids:
            self._deleted_strokes.add(stroke_id)
            self._last_node_by_stroke.pop(stroke_id, None)
            return
        if defer:
            self._pending_delete_nodes[stroke_id] = node_ids
            self._deleted_strokes.add(stroke_id)
            self._last_node_by_stroke.pop(stroke_id, None)
            return
        self._remove_nodes(node_ids)
        self._deleted_strokes.add(stroke_id)
        self._last_node_by_stroke.pop(stroke_id, None)

    def flush_deletes(self) -> None:
        if not self._pending_delete_nodes:
            return
        all_nodes: list[int] = []
        for node_ids in self._pending_delete_nodes.values():
            all_nodes.extend(node_ids)
        self._pending_delete_nodes.clear()
        if all_nodes:
            self._remove_nodes(all_nodes)

    def _remove_nodes(self, node_ids: list[int]) -> None:
        if hasattr(self.g, "remove_nodes"):
            self.g.remove_nodes(node_ids)
        elif hasattr(self.g, "remove_node"):
            for node_id in node_ids:
                self.g.remove_node(node_id)

    def smooth_stroke(self, stroke_id: int, iterations: int = 3) -> None:
        """
        Smooth stroke using bidirectional neighbor averaging.
        Output attaches x_smooth/y_smooth attributes on nodes.
        """
        from drot.graph.smoothing import drot_smooth

        if stroke_id in self._deleted_strokes:
            return
        subgraph = self.stroke_subgraph(stroke_id)
        algo = drot_smooth(iterations=iterations)
        subgraph.apply(algo)

    def save_bundle(self, path: str) -> None:
        self.flush_deletes()
        if hasattr(self.g, "save_bundle"):
            self.g.save_bundle(path)
            return
        table = self.g.table()
        if hasattr(table, "save_bundle"):
            table.save_bundle(path)
            return
        raise RuntimeError("Groggy save_bundle not available on this version.")

    def stroke_points(
        self,
        stroke_id: int,
        attr_x: str = "x",
        attr_y: str = "y",
    ) -> list[tuple[float, float, float]]:
        points: list[tuple[float, float, float]] = []
        for node_id in self.nodes_for_stroke(stroke_id):
            t = self.get_attr(node_id, "t")
            x = self.get_attr(node_id, attr_x)
            y = self.get_attr(node_id, attr_y)
            if t is None or x is None or y is None:
                continue
            points.append((float(t), float(x), float(y)))
        points.sort(key=lambda item: item[0])
        return points

    def get_attr(self, node_id: int, key: str) -> Any:
        value = self.g.get_node_attribute(node_id, key)
        if value is None:
            return None
        return value.value if hasattr(value, "value") else value


@dataclass(frozen=True)
class DrotRef:
    store: DrotStore
    node_id: int

    def get(self, key: str, default: Any = None) -> Any:
        value = self.store.get_attr(self.node_id, key)
        if value is None:
            return default
        return value

    def set(self, **attrs: Any) -> None:
        self.store.g.nodes.set_attrs({self.node_id: attrs})

    @property
    def x(self) -> float:
        return float(self.get("x"))

    @property
    def y(self) -> float:
        return float(self.get("y"))

    @property
    def t(self) -> float:
        return float(self.get("t"))

    @property
    def stroke_id(self) -> int:
        return int(self.get("stroke_id"))


@dataclass(frozen=True)
class StrokeRef:
    store: DrotStore
    stroke_id: int

    def nodes(self) -> Iterable[int]:
        return self.store.nodes_for_stroke(self.stroke_id)

    def subgraph(self):
        return self.store.stroke_subgraph(self.stroke_id)

    def drots(self) -> Iterable[DrotRef]:
        for nid in self.nodes():
            yield DrotRef(self.store, nid)

    def smooth(self, iterations: int = 3) -> None:
        self.store.smooth_stroke(self.stroke_id, iterations=iterations)
