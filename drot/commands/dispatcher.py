from __future__ import annotations

from drot.commands.registry import CommandRegistry
from drot.commands.types import CommandContext


class CommandDispatcher:
    def __init__(self, registry: CommandRegistry) -> None:
        self._registry = registry

    def execute(self, command_id: str, ctx: CommandContext, args: dict | None = None) -> bool:
        spec = self._registry.get(command_id)
        if spec is None:
            return False
        if spec.when_enabled and not spec.when_enabled(ctx):
            return False
        spec.run(ctx, args)
        return True
