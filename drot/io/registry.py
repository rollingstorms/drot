from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class ExporterSpec:
    id: str
    label: str
    extensions: list[str]
    run: Callable


@dataclass
class ImporterSpec:
    id: str
    label: str
    extensions: list[str]
    run: Callable


class IORegistry:
    def __init__(self) -> None:
        self._exporters: dict[str, ExporterSpec] = {}
        self._importers: dict[str, ImporterSpec] = {}

    def register_exporter(self, spec: ExporterSpec) -> None:
        self._exporters[spec.id] = spec

    def register_importer(self, spec: ImporterSpec) -> None:
        self._importers[spec.id] = spec

    def exporters(self) -> list[ExporterSpec]:
        return list(self._exporters.values())

    def importers(self) -> list[ImporterSpec]:
        return list(self._importers.values())


def default_io_registry() -> IORegistry:
    from drot.io.exporters.png import export_png
    from drot.io.exporters.svg import export_svg

    registry = IORegistry()
    registry.register_exporter(
        ExporterSpec(
            id="export.png",
            label="Export PNG",
            extensions=[".png"],
            run=export_png,
        )
    )
    registry.register_exporter(
        ExporterSpec(
            id="export.svg",
            label="Export SVG",
            extensions=[".svg"],
            run=export_svg,
        )
    )
    return registry
