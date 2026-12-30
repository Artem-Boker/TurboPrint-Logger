from __future__ import annotations

__all__ = ()

from difflib import unified_diff
from json import dumps
from pathlib import Path

from typer import Exit, echo

from ._common import load, masked


def run(first: Path, second: Path) -> None:
    """Сравнить два конфига; код 1, если различаются."""
    raw = [load(path, interpolate=False) for path in (first, second)]
    texts = [
        dumps(masked(data), ensure_ascii=False, indent=2, sort_keys=True).splitlines()
        for data in raw
    ]
    for line in unified_diff(texts[0], texts[1], str(first), str(second), lineterm=""):
        echo(line)
    if raw[0] != raw[1]:
        if texts[0] == texts[1]:
            echo("Различаются только скрытые секреты")
        raise Exit(1)
    echo("Различий нет")
