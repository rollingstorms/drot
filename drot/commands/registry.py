from __future__ import annotations

from drot.commands.types import CommandSpec


class CommandRegistry:
    def __init__(self) -> None:
        self._commands: dict[str, CommandSpec] = {}

    def register(self, spec: CommandSpec) -> None:
        self._commands[spec.id] = spec

    def get(self, command_id: str) -> CommandSpec | None:
        return self._commands.get(command_id)

    def list(self) -> list[CommandSpec]:
        return list(self._commands.values())
