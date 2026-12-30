from __future__ import annotations

__all__ = ()

from pathlib import Path

from typer import echo

from ._common import fail, load, loggers_of, masked, render


def run(file: Path, logger: str) -> None:
    """Настройки одного логгера."""
    loggers = loggers_of(load(file))
    if logger not in loggers:
        fail(f"Нет логгера {logger}. Есть: {', '.join(loggers)}")
    echo(render(masked({logger: loggers[logger]}), "json"), nl=False)
