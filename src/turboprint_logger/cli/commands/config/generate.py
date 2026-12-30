from __future__ import annotations

__all__ = ()

from pathlib import Path
from typing import Annotated, Any

from typer import Argument

from ._common import fail, output, render
from ._profiles import PROFILES

_ALL: tuple[str, ...] = PROFILES.__value__.__args__


def _profile(name: str) -> dict[str, Any]:
    levels = {"dev": "DEBUG", "prod": "INFO", "test": "WARNING"}
    logger: dict[str, Any] = {"level": levels.get(name, "INFO")}
    if name == "minimal":
        logger["handlers"] = ["StreamHandler"]
    else:
        stream: dict[str, Any] = {"name": "StreamHandler"}
        if name == "json":
            stream["formatter"] = "JSONFormatter"
        logger["handlers"] = [stream]
        logger["processors"] = ["SecurityProcessor"]
    if name == "prod":
        logger["handlers"].append({
            "name": "RotatingFileHandler",
            "file_path": "logs/app.log",
            "max_bytes": 10_000_000,
            "backup_count": 5,
        })  # ty: ignore[invalid-argument-type]
    return {"loggers": {"app": logger}}


def run(
    profile: Annotated[str, Argument()] = "standard",
    *,
    out: Path | None = None,
    force: bool = False,
) -> None:
    """Создать конфиг: dev, prod, test, json, minimal, standard."""
    if profile not in _ALL:
        fail(f"Нет профиля {profile}. Есть: {', '.join(_ALL)}")
    kind = out.suffix.lower().removeprefix(".") if out else "json"
    output(render(_profile(profile), kind), out, force=force)
