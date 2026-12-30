from __future__ import annotations

__all__ = ()

from pathlib import Path

from typer import echo

from ._common import check, fail, load


def run(file: Path) -> None:
    """Проверить конфиг, ничего не создавая."""
    if errors := check(load(file)):
        fail("\n".join(errors))
    echo("OK")
