from __future__ import annotations

from drot.commands.registry import CommandRegistry
from drot.commands.types import CommandContext, CommandSpec


def register_builtin_commands(registry: CommandRegistry) -> None:
    registry.register(
        CommandSpec(
            id="edit.undo",
            label="Undo",
            category="edit",
            run=_cmd_undo,
        )
    )
    registry.register(
        CommandSpec(
            id="edit.redo",
            label="Redo",
            category="edit",
            run=_cmd_redo,
        )
    )
    registry.register(
        CommandSpec(
            id="stroke.delete_selection",
            label="Delete Selection",
            category="stroke",
            run=_cmd_delete_selection,
        )
    )
    registry.register(
        CommandSpec(
            id="stroke.width_increase",
            label="Increase Stroke Width",
            category="stroke",
            run=_cmd_width_increase,
        )
    )
    registry.register(
        CommandSpec(
            id="stroke.width_decrease",
            label="Decrease Stroke Width",
            category="stroke",
            run=_cmd_width_decrease,
        )
    )
    registry.register(
        CommandSpec(
            id="file.save",
            label="Save",
            category="file",
            run=_cmd_save,
        )
    )
    registry.register(
        CommandSpec(
            id="file.save_as",
            label="Save As",
            category="file",
            run=_cmd_save_as,
        )
    )
    registry.register(
        CommandSpec(
            id="file.open",
            label="Open",
            category="file",
            run=_cmd_open,
        )
    )
    registry.register(
        CommandSpec(
            id="file.export_png",
            label="Export PNG",
            category="file",
            run=_cmd_export_png,
        )
    )
    registry.register(
        CommandSpec(
            id="file.export_svg",
            label="Export SVG",
            category="file",
            run=_cmd_export_svg,
        )
    )
    registry.register(
        CommandSpec(
            id="file.import_svg",
            label="Import SVG",
            category="file",
            run=_cmd_import_svg,
        )
    )
    registry.register(
        CommandSpec(
            id="tool.brush",
            label="Brush Tool",
            category="tool",
            run=_cmd_tool_brush,
        )
    )
    registry.register(
        CommandSpec(
            id="tool.select",
            label="Select Tool",
            category="tool",
            run=_cmd_tool_select,
        )
    )
    registry.register(
        CommandSpec(
            id="tool.eraser",
            label="Eraser Tool",
            category="tool",
            run=_cmd_tool_eraser,
        )
    )
    registry.register(
        CommandSpec(
            id="view.backend_cpu",
            label="Renderer CPU",
            category="view",
            run=_cmd_backend_cpu,
        )
    )
    registry.register(
        CommandSpec(
            id="view.backend_gpu",
            label="Renderer GPU",
            category="view",
            run=_cmd_backend_gpu,
        )
    )


def _cmd_undo(ctx: CommandContext, args: dict | None = None) -> None:
    command = ctx.history.undo()
    if command is not None:
        ctx.apply_command(command)


def _cmd_redo(ctx: CommandContext, args: dict | None = None) -> None:
    command = ctx.history.redo()
    if command is not None:
        ctx.apply_command(command)


def _cmd_delete_selection(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.delete_selection()


def _cmd_save(ctx: CommandContext, args: dict | None = None) -> None:
    path = ctx.session.get("save_path")
    if path:
        ctx.view.save_project(path)
    else:
        _cmd_save_as(ctx, args)


def _cmd_save_as(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.save_project_as()


def _cmd_open(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.open_project()


def _cmd_export_png(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.export_png()


def _cmd_export_svg(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.export_svg()


def _cmd_import_svg(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.import_svg()


def _cmd_width_increase(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.adjust_selection_width(delta=1.0)


def _cmd_width_decrease(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.adjust_selection_width(delta=-1.0)


def _cmd_tool_brush(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.set_tool_mode("brush")


def _cmd_tool_select(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.set_tool_mode("select")


def _cmd_tool_eraser(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.set_tool_mode("eraser")


def _cmd_backend_cpu(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.set_renderer_backend("cpu")


def _cmd_backend_gpu(ctx: CommandContext, args: dict | None = None) -> None:
    ctx.view.set_renderer_backend("gpu")
