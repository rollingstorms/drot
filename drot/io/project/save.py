from __future__ import annotations

import json
from pathlib import Path

from drot.doc.document import Document
from drot.io.project.format import serialize_document
from drot.io.project.manifest import ProjectManifest


def save_project(path: str | Path, doc: Document) -> None:
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    manifest = ProjectManifest.new()
    (path / "manifest.json").write_text(
        json.dumps(manifest.__dict__, indent=2), encoding="utf-8"
    )
    (path / "doc.json").write_text(
        json.dumps(serialize_document(doc), indent=2), encoding="utf-8"
    )
