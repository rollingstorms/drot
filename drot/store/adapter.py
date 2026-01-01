from __future__ import annotations

from drot.doc.commands import AddStroke, DeleteStroke, ModifyStrokeStyle


class StoreAdapter:
    def __init__(self, store) -> None:
        self._store = store

    def apply(self, command) -> None:
        if isinstance(command, AddStroke):
            self._store.add_stroke_samples(command.stroke.id, command.stroke.samples)
        elif isinstance(command, DeleteStroke):
            self._store.delete_stroke(command.stroke_id, defer=True)
        elif isinstance(command, ModifyStrokeStyle):
            # Style-only change does not affect raw samples; no store write for now.
            return

    def flush(self) -> None:
        self._store.flush_deletes()

    @property
    def store(self):
        return self._store
