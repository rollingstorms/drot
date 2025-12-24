from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class Sample:
    t: float
    x: float
    y: float
    dx: float
    dy: float
    speed: float
    pressure: Optional[float] = None

    def as_dict(self) -> dict:
        return {
            "t": self.t,
            "x": self.x,
            "y": self.y,
            "dx": self.dx,
            "dy": self.dy,
            "speed": self.speed,
            "pressure": self.pressure,
        }


@dataclass
class Stroke:
    id: int
    samples: list[Sample] = field(default_factory=list)

    def append(self, sample: Sample) -> None:
        self.samples.append(sample)
