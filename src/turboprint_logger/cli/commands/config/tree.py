from __future__ import annotations

__all__ = ()

from pathlib import Path

from rich.markup import escape
from rich.tree import Tree

from turboprint_logger.cli.base import console

from ._common import load, loggers_of


def run(file: Path) -> None:
    """Дерево логгеров из конфига."""
    loggers = loggers_of(load(file))
    root = Tree("root")
    nodes = {"root": root}
    for name in sorted(loggers):
        parts = [] if name == "root" else name.split(".")
        for size in range(1, len(parts) + 1):
            key = ".".join(parts[:size])
            if key not in nodes:
                parent = nodes[".".join(parts[: size - 1]) or "root"]
                nodes[key] = parent.add(escape(parts[size - 1]))
        level = loggers[name].get("level", "наследуется")
        nodes[name].label = escape(f"{parts[-1] if parts else 'root'} ({level})")
    console.print(root)
