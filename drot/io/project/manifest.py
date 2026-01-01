from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class ProjectManifest:
    version: str
    created_at: str
    updated_at: str

    @classmethod
    def new(cls, version: str = "0.1") -> "ProjectManifest":
        now = datetime.utcnow().isoformat()
        return cls(version=version, created_at=now, updated_at=now)
