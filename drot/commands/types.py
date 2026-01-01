from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Optional

from drot.doc.commands import Command
from drot.doc.document import Document
from drot.doc.history import History


@dataclass
class CommandContext:
    doc: Document
    history: History
    renderer: Any
    store: Any
    view: Any
    apply_command: Callable[[Command], None]
    session: dict[str, Any] = field(default_factory=dict)


@dataclass
class CommandSpec:
    id: str
    label: str
    category: str
    run: Callable[[CommandContext, Optional[dict[str, Any]]], None]
    when_enabled: Optional[Callable[[CommandContext], bool]] = None
