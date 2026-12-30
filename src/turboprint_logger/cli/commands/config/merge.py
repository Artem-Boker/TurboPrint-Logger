from __future__ import annotations

__all__ = ()

from pathlib import Path
from typing import Any

from ._common import load, loggers_of, output, render


def _merge(first: dict[str, Any], second: dict[str, Any]) -> dict[str, Any]:
    result = dict(first)
    for key, value in second.items():
        old = result.get(key)
        if key in {"handlers", "filters", "processors", "tags"} and isinstance(
            old, list
        ):
            result[key] = old + [item for item in value if item not in old]
        elif key in {"context", "flags"} and isinstance(old, dict):
            result[key] = {**old, **value}
        else:
            result[key] = value
    return result


def run(
    first: Path, second: Path, *, out: Path | None = None, force: bool = False
) -> None:
    """Объединить конфиги: второй дополняет первый."""
    base, extra = (load(path, interpolate=False) for path in (first, second))
    loggers = dict(loggers_of(base))
    for name, config in loggers_of(extra).items():
        loggers[name] = _merge(loggers.get(name, {}), config)
    kind = (out or first).suffix.lower().removeprefix(".")
    output(render({**base, **extra, "loggers": loggers}, kind), out, force=force)
