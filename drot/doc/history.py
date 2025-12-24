from __future__ import annotations

from drot.doc.commands import Command
from drot.doc.document import Document


class History:
    def __init__(self, doc: Document) -> None:
        self._doc = doc
        self._undo: list[Command] = []
        self._redo: list[Command] = []

    def apply(self, command: Command) -> None:
        command.apply(self._doc)
        self._undo.append(command)
        self._redo.clear()

    def undo(self) -> Command | None:
        if not self._undo:
            return None
        command = self._undo.pop()
        inverse = command.invert(self._doc)
        inverse.apply(self._doc)
        self._redo.append(command)
        return inverse

    def redo(self) -> Command | None:
        if not self._redo:
            return None
        command = self._redo.pop()
        command.apply(self._doc)
        self._undo.append(command)
        return command
