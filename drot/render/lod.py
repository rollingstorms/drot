from __future__ import annotations


def select_lod(zoom: float) -> int:
    if zoom < 0.5:
        return 2
    if zoom < 1.0:
        return 1
    return 0
