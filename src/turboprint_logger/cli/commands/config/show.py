from __future__ import annotations

__all__ = ()

from pathlib import Path

from typer import echo

from ._common import load, masked, render


def run(file: Path, *, to: str = "json") -> None:
    """Показать конфиг после подстановки переменных (секреты скрыты)."""
    echo(render(masked(load(file)), to), nl=False)
