from __future__ import annotations

import json
from pathlib import Path

from drot.core.models import Stroke


def export_strokes_jsonl(strokes: list[Stroke], path: str | Path) -> None:
    out_path = Path(path)
    with out_path.open("w", encoding="utf-8") as handle:
        for stroke in strokes:
            for sample in stroke.samples:
                payload = sample.as_dict() | {"stroke_id": stroke.id}
                handle.write(json.dumps(payload) + "\n")
