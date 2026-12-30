from __future__ import annotations

__all__ = ()

from inspect import signature
from json import dumps
from pathlib import Path
from typing import Any

from typer import Exit, echo

from turboprint_logger import ConfigManager
from turboprint_logger.core import plugins
from turboprint_logger.core.levels import Level
from turboprint_logger.processors import SecurityProcessor
from turboprint_logger.utils.normalizers import normalize_logger_name

LISTS = {"handlers": "handler", "filters": "filter", "processors": "processor"}
TYPES = {"context": dict, "flags": dict, "tags": list}
KEYS = {"level", "formatter", "propagate", "status", *LISTS, *TYPES}


def fail(message: object) -> None:
    echo(str(message), err=True)
    raise Exit(1)


def load(path: Path, *, interpolate: bool = True) -> dict[str, Any]:
    """Прочитать конфиг; без interpolate переменные `${...}` остаются как есть."""
    manager = ConfigManager()
    try:
        if interpolate:
            return manager.parse_file(path)
        parser = manager._parsers[path.suffix.lower().removeprefix(".")]
        data = parser(path.read_text(encoding="utf-8"))
    except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
        fail(f"{path}: {exc!r}" if isinstance(exc, KeyError) else f"{path}: {exc}")
    return data


def loggers_of(data: dict[str, Any]) -> dict[str, Any]:
    loggers = data.get("loggers", {})
    if not isinstance(loggers, dict) or not all(
        isinstance(item, dict) for item in loggers.values()
    ):
        fail("loggers должен быть словарём словарей")
    return loggers


def _check_element(kind: str, spec: object, where: str) -> list[str]:
    spec = {"name": spec} if isinstance(spec, str) else spec
    if not isinstance(spec, dict) or not isinstance(spec.get("kwargs", {}), dict):
        return [f"{where}: неверное описание {spec!r}"]
    kwargs = {k: v for k, v in spec.items() if k not in {"name", "kwargs"}}
    kwargs = {**spec.get("kwargs", {}), **kwargs}
    try:
        cls = getattr(plugins, f"get_{kind}")(str(spec.get("name", "")))
        signature(cls).bind(**kwargs)
    except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
        return [f"{where}: {exc}"]
    errors = []
    for key in ("level", "min_level", "max_level"):
        if key in kwargs:
            errors += _check_level(kwargs[key], f"{where}.{key}")
    if "formatter" in kwargs:
        errors += _check_element("formatter", kwargs["formatter"], f"{where}.formatter")
    for index, item in enumerate(kwargs.get("filters") or []):
        errors += _check_element("filter", item, f"{where}.filters[{index}]")
    return errors


def _check_level(value: object, where: str) -> list[str]:
    found = (isinstance(value, str) and Level.get_by_name(value)) or (
        type(value) is int and Level.get_by_value(value)
    )
    return [] if found else [f"{where}: неизвестный уровень {value!r}"]


def check(data: dict[str, Any]) -> list[str]:
    plugins.load_entry_points()
    errors = []
    for name, config in loggers_of(data).items():
        try:
            normalize_logger_name(str(name))
        except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
            errors.append(str(exc))
        errors += [f"{name}: неизвестный ключ {key}" for key in set(config) - KEYS]
        if "level" in config:
            errors += _check_level(config["level"], f"{name}.level")
        if "formatter" in config:
            where = f"{name}.formatter"
            errors += _check_element("formatter", config["formatter"], where)
        for key, kind in LISTS.items():
            items = config.get(key, [])
            if not isinstance(items, list):
                errors.append(f"{name}.{key}: нужен список")
                continue
            for index, item in enumerate(items):
                errors += _check_element(kind, item, f"{name}.{key}[{index}]")
        errors += [
            f"{name}.{key}: нужен {kind.__name__}"
            for key, kind in TYPES.items()
            if key in config and not isinstance(config[key], kind)
        ]
    return errors


def masked(data: Any) -> Any:  # ruff: ignore[any-type]
    processor = SecurityProcessor()

    def walk(item: Any) -> Any:  # ruff: ignore[any-type]
        if isinstance(item, str):
            return processor.mask_text(item)
        if isinstance(item, list):
            return [walk(value) for value in item]
        if isinstance(item, dict):
            return {
                key: "******" if processor._is_sensitive(str(key)) else walk(value)
                for key, value in item.items()
            }
        return item

    return walk(data)


def render(data: dict[str, Any], kind: str) -> str:
    if kind == "json":
        return dumps(data, ensure_ascii=False, indent=2, default=str) + "\n"
    if kind in {"yaml", "yml"}:
        try:
            from yaml import safe_dump  # ruff: ignore[import-outside-top-level]
        except ImportError:
            fail("Для YAML установите pyyaml")
        return safe_dump(data, allow_unicode=True, sort_keys=False)
    fail(f"Неизвестный формат: {kind}")
    return ""


def output(text: str, path: Path | None, *, force: bool) -> None:
    if path is None:
        echo(text, nl=False)
        return
    if path.exists() and not force:
        fail(f"{path} уже существует, добавьте --force")
    path.write_text(text, encoding="utf-8")
