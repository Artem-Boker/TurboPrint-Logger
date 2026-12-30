from __future__ import annotations

__all__ = ()

from pathlib import Path

from typer import echo

from ._common import check, fail, load, loggers_of


def _handler_notes(name: str, handlers: list, paths: dict[str, str]) -> list[str]:
    notes = []
    for handler in handlers:
        if isinstance(handler, str):
            continue
        kwargs = {**handler.get("kwargs", {}), **handler}
        if handler["name"] == "FileHandler":
            notes.append(f"{name}: FileHandler без ротации")
        if path := kwargs.get("file_path"):
            if path in paths:
                notes.append(f"{name}: файл {path} уже занят: {paths[path]}")
            paths[path] = name
    return notes


def run(file: Path, *, strict: bool = False) -> None:
    """Советы по конфигу; --strict даёт код 1 при замечаниях."""
    data = load(file, interpolate=False)
    if errors := check(load(file)):
        fail("\n".join(errors))
    notes = [f"неизвестный корневой ключ {key}" for key in data if key != "loggers"]
    paths: dict[str, str] = {}
    for name, config in loggers_of(data).items():
        if str(config.get("level", "")).upper() in {"NOTSET", "TRACE", "DEBUG"}:
            notes.append(f"{name}: подробный уровень {config['level']}")
        processors = [
            item if isinstance(item, str) else item.get("name")
            for item in config.get("processors", [])
        ]
        if "SecurityProcessor" not in processors:
            notes.append(f"{name}: нет SecurityProcessor")
        notes += _handler_notes(name, config.get("handlers", []), paths)
    echo("\n".join(notes) or "Замечаний нет")
    if notes and strict:
        fail("")
