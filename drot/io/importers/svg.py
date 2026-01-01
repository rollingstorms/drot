from __future__ import annotations

import re
from pathlib import Path

from drot.core.models import Sample
from drot.doc.document import StrokeModel


def import_svg(path: str | Path) -> list[StrokeModel]:
    text = Path(path).read_text(encoding="utf-8")
    paths = re.findall(r'd="([^"]+)"', text)
    strokes: list[StrokeModel] = []
    stroke_id = 1
    for d in paths:
        points = _parse_path(d)
        if len(points) < 2:
            continue
        samples = []
        prev_x, prev_y = points[0]
        t = 0.0
        for x, y in points:
            dx = x - prev_x
            dy = y - prev_y
            samples.append(
                Sample(
                    t=t,
                    x=x,
                    y=y,
                    dx=dx,
                    dy=dy,
                    speed=(dx * dx + dy * dy) ** 0.5,
                )
            )
            prev_x, prev_y = x, y
            t += 1.0
        strokes.append(StrokeModel(id=stroke_id, samples=samples))
        stroke_id += 1
    return strokes


def _parse_path(d: str) -> list[tuple[float, float]]:
    tokens = re.split(r"[ ,]+", d.strip())
    points: list[tuple[float, float]] = []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if token.upper() in {"M", "L"}:
            i += 1
            if i + 1 >= len(tokens):
                break
            x = float(tokens[i])
            y = float(tokens[i + 1])
            points.append((x, y))
            i += 2
        else:
            try:
                x = float(token)
                y = float(tokens[i + 1])
                points.append((x, y))
                i += 2
            except (ValueError, IndexError):
                i += 1
    return points
