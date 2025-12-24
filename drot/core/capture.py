from __future__ import annotations

import math
from typing import Optional

from drot.core.models import Sample, Stroke
from drot.core.store import DrotStore


class DrotRecorder:
    def __init__(self, store: Optional[DrotStore] = None) -> None:
        self._strokes: list[Stroke] = []
        self._current: Optional[Stroke] = None
        self._prev_sample: Optional[Sample] = None
        self._next_stroke_id = 1
        self._store = store

    @property
    def strokes(self) -> list[Stroke]:
        return self._strokes

    @property
    def current(self) -> Optional[Stroke]:
        return self._current

    def start_stroke(self) -> Stroke:
        stroke = Stroke(id=self._next_stroke_id)
        self._next_stroke_id += 1
        self._strokes.append(stroke)
        self._current = stroke
        self._prev_sample = None
        if self._store is not None:
            self._store.begin_stroke(stroke.id)
        return stroke

    def end_stroke(self) -> None:
        if self._current is not None and self._store is not None:
            self._store.add_stroke_samples(self._current.id, self._current.samples)
            self._store.end_stroke(self._current.id)
        self._current = None
        self._prev_sample = None

    def record_sample(
        self,
        t: float,
        x: float,
        y: float,
        pressure: Optional[float] = None,
    ) -> Sample:
        if self._current is None:
            self.start_stroke()

        if self._prev_sample is None:
            dx = 0.0
            dy = 0.0
        else:
            dx = x - self._prev_sample.x
            dy = y - self._prev_sample.y

        speed = math.hypot(dx, dy)
        sample = Sample(t=t, x=x, y=y, dx=dx, dy=dy, speed=speed, pressure=pressure)
        self._current.append(sample)
        self._prev_sample = sample
        return sample
