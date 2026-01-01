from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class BrushConfig:
    smooth_window: int = 5
    resample_step: float = 1.5


@dataclass
class AppConfig:
    brush: BrushConfig = field(default_factory=BrushConfig)
    autosave_seconds: float = 120.0
    store_flush_seconds: float = 2.0
    zoom_step: float = 1.1

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "AppConfig":
        brush = data.get("brush", {})
        return cls(
            brush=BrushConfig(
                smooth_window=int(brush.get("smooth_window", 5)),
                resample_step=float(brush.get("resample_step", 1.5)),
            ),
            autosave_seconds=float(data.get("autosave_seconds", 120.0)),
            store_flush_seconds=float(data.get("store_flush_seconds", 2.0)),
            zoom_step=float(data.get("zoom_step", 1.1)),
        )


def default_config_path() -> Path:
    return Path.home() / ".config" / "drot" / "config.json"


def load_config(path: str | Path | None = None) -> AppConfig:
    if path is None:
        path = default_config_path()
    path = Path(path)
    if not path.exists():
        return AppConfig()
    data = json.loads(path.read_text(encoding="utf-8"))
    return AppConfig.from_dict(data)


def save_config(config: AppConfig, path: str | Path | None = None) -> None:
    if path is None:
        path = default_config_path()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config.to_dict(), indent=2), encoding="utf-8")
