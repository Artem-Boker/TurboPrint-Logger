from __future__ import annotations

__all__ = ()

from pathlib import Path

from ._common import load, output, render

_ORDER = (
    "level",
    "propagate",
    "status",
    "formatter",
    "handlers",
    "filters",
    "processors",
    "context",
    "tags",
    "flags",
)


def run(file: Path, *, to: str | None = None, write: bool = False) -> None:
    """Единое оформление и порядок ключей; --write переписывает файл."""
    data = load(file, interpolate=False)
    if "loggers" in data:
        data["loggers"] = {
            name: dict(
                sorted(
                    config.items(),
                    key=lambda x: _ORDER.index(x[0]) if x[0] in _ORDER else len(_ORDER),
                )
            )
            for name, config in sorted(data["loggers"].items())
        }
    current = file.suffix.lower().removeprefix(".")
    target = file.with_suffix(f".{to}") if to and to != current else file
    text = render(data, to or current)
    # другой формат не должен молча затирать существующий файл
    output(text, target if write else None, force=target == file)
