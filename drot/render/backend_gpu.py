from __future__ import annotations

from drot.render.renderer import Renderer


class GPUBackend(Renderer):
    """
    Placeholder GPU backend. Uses no rendering yet; API-compatible with Renderer.
    """

    def apply(self, command) -> None:
        return

    def update_draft(self, points) -> None:
        return

    def clear_draft(self) -> None:
        return
