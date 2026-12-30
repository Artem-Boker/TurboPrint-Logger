from __future__ import annotations

__all__ = ()

from pathlib import Path
from typing import Any

from typer import echo

from ._common import fail, load, output, render

_LEVELS = {"WARN": "WARNING"}
_HANDLERS = {
    "logging.StreamHandler": ("StreamHandler", {}),
    "logging.NullHandler": ("NullHandler", {}),
    "logging.FileHandler": (
        "FileHandler",
        {"filename": "file_path", "encoding": "encoding"},
    ),
    "logging.handlers.RotatingFileHandler": (
        "RotatingFileHandler",
        {
            "filename": "file_path",
            "maxBytes": "max_bytes",
            "backupCount": "backup_count",
            "encoding": "encoding",
        },
    ),
}


def _level(value: object) -> str:
    return _LEVELS.get(str(value).upper(), str(value).upper())


def _handler(
    key: str, handler: dict[str, Any], skipped: set[str]
) -> dict[str, Any] | None:
    if handler.get("class") not in _HANDLERS:
        skipped.add(f"handler {key}")
        return None
    name, arguments = _HANDLERS[handler["class"]]
    item = {"name": name}
    item |= {new: handler[old] for old, new in arguments.items() if old in handler}
    limits = {"max_bytes", "backup_count"}
    # без обоих пределов стандартный обработчик не выполняет ротацию
    if name == "RotatingFileHandler" and not all(item.get(x) for x in limits):
        item = {k: v for k, v in item.items() if k not in limits}
        item["name"] = "FileHandler"
    if level := handler.get("level"):
        item["level"] = _level(level)
    known = {"class", "level", *arguments}
    skipped |= {f"{key}.{extra}" for extra in set(handler) - known}
    return item


def run(file: Path, *, out: Path | None = None, force: bool = False) -> None:
    """Перенести конфиг стандартного logging (dictConfig, version: 1)."""
    data = load(file, interpolate=False)
    if data.get("version") != 1:
        fail("Ожидается конфиг logging.config.dictConfig, где version равна 1")
    skipped: set[str] = {"formatters", "filters"} & set(data)
    loggers = dict(data.get("loggers", {}))
    if "root" in data:
        loggers["root"] = data["root"]
    result: dict[str, Any] = {}
    for name, source in loggers.items():
        target: dict[str, Any] = {}
        if level := source.get("level"):
            target["level"] = _level(level)
        if "propagate" in source:
            target["propagate"] = source["propagate"]
        for key in source.get("handlers", []):
            handler = data.get("handlers", {}).get(key, {})
            if item := _handler(key, handler, skipped):
                target.setdefault("handlers", []).append(item)
        result[name] = target
    kind = (out or file).suffix.lower().removeprefix(".")
    output(render({"loggers": result}, kind), out, force=force)
    if skipped:
        echo(f"Пропущено: {', '.join(sorted(skipped))}", err=True)
