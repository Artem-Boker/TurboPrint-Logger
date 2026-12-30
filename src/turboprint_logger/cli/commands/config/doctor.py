from __future__ import annotations

__all__ = ()

from importlib.metadata import PackageNotFoundError, version
from os import W_OK, access
from pathlib import Path
from platform import platform, python_version
from typing import Annotated, Any

from typer import Argument, echo

from ._common import check, fail, load, loggers_of


def _check_folders(data: dict[str, Any]) -> list[str]:
    problems = []
    for name, config in loggers_of(data).items():
        for handler in config.get("handlers", []):
            if isinstance(handler, str):
                continue
            kwargs = {**handler.get("kwargs", {}), **handler}
            if not (path := kwargs.get("file_path")):
                continue
            folder = Path(path).expanduser().absolute().parent
            while not folder.exists():
                folder = folder.parent
            if not folder.is_dir() or not access(folder, W_OK):
                problems.append(f"{name}: нет записи в {folder}")
    return problems


def run(file: Annotated[Path | None, Argument()] = None) -> None:
    echo(f"Python {python_version()}, {platform()}")
    for package in (
        "TurboPrint-Logger",
        "colorama",
        "emoji",
        "markupsafe",
        "typer",
        "rich",
        "pyyaml",
        "orjson",
    ):
        try:
            echo(f"{package}: {version(package)}")
        except PackageNotFoundError:
            echo(f"{package}: не установлен")
    if file is None:
        return
    data = load(file)
    problems = check(data) + _check_folders(data)
    if problems:
        fail("\n".join(problems))
    echo("Конфиг: OK")
