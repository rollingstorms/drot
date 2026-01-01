from __future__ import annotations

from drot.doc.document import Document, StrokeModel


def serialize_document(doc: Document) -> dict:
    strokes = []
    for stroke in doc.strokes_in_order():
        strokes.append(
            {
                "id": stroke.id,
                "samples": [
                    {
                        "t": s.t,
                        "x": s.x,
                        "y": s.y,
                        "dx": s.dx,
                        "dy": s.dy,
                        "speed": s.speed,
                        "pressure": s.pressure,
                    }
                    for s in stroke.samples
                ],
                "style": {
                    "color": stroke.style.color,
                    "width": stroke.style.width,
                    "opacity": stroke.style.opacity,
                },
            }
        )
    return {"strokes": strokes}
