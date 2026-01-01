from __future__ import annotations

from PySide6.QtWidgets import QMenuBar

from drot.commands.dispatcher import CommandDispatcher
from drot.commands.registry import CommandRegistry
from drot.commands.types import CommandContext
from drot.ui.menu.spec import MenuItem, MenuSpec


def build_menu_bar(
    menu_bar: QMenuBar,
    menus: list[MenuSpec],
    registry: CommandRegistry,
    dispatcher: CommandDispatcher,
    ctx_provider,
) -> None:
    menu_bar.clear()
    for menu_spec in menus:
        menu = menu_bar.addMenu(menu_spec.name)
        for item in menu_spec.items:
            if item.separator:
                menu.addSeparator()
                continue
            action = menu.addAction(item.label)
            if item.command_id is None:
                action.setEnabled(False)
                continue

            def _make_trigger(cmd_id: str):
                return lambda: dispatcher.execute(cmd_id, ctx_provider())

            action.triggered.connect(_make_trigger(item.command_id))
