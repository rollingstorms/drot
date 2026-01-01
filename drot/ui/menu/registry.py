from __future__ import annotations

from drot.ui.menu.spec import MenuSpec


class MenuRegistry:
    def __init__(self) -> None:
        self._menus: list[MenuSpec] = []

    def register(self, menu: MenuSpec) -> None:
        self._menus.append(menu)

    def list(self) -> list[MenuSpec]:
        return list(self._menus)


def default_menus() -> list[MenuSpec]:
    from drot.ui.menu.spec import MenuItem, MenuSpec

    return [
        MenuSpec(
            name="File",
            items=[
                MenuItem(label="Open", command_id="file.open"),
                MenuItem(label="Import SVG", command_id="file.import_svg"),
                MenuItem(label="Save", command_id="file.save"),
                MenuItem(label="Save As", command_id="file.save_as"),
                MenuItem(label="Export PNG", command_id="file.export_png"),
                MenuItem(label="Export SVG", command_id="file.export_svg"),
            ],
        ),
        MenuSpec(
            name="Edit",
            items=[
                MenuItem(label="Undo", command_id="edit.undo"),
                MenuItem(label="Redo", command_id="edit.redo"),
                MenuItem(label="Delete", command_id="stroke.delete_selection"),
            ],
        ),
        MenuSpec(
            name="View",
            items=[
                MenuItem(label="Renderer CPU", command_id="view.backend_cpu"),
                MenuItem(label="Renderer GPU", command_id="view.backend_gpu"),
            ],
        ),
    ]
