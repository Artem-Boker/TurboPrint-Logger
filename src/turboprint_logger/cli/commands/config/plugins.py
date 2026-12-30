from __future__ import annotations

__all__ = ()

from typer import echo

from turboprint_logger.core import plugins


def run() -> None:
    """Доступные компоненты, включая плагины из entry points."""
    plugins.load_entry_points()
    for title, registry in (
        ("handlers", plugins._handlers),
        ("formatters", plugins._formatters),
        ("filters", plugins._filters),
        ("processors", plugins._processors),
    ):
        echo(f"{title}: {', '.join(sorted(registry))}")
