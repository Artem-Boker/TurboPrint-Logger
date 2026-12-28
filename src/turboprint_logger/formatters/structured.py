from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import date, datetime, time
from typing import Any

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Formatter
from turboprint_logger.utils.traceback import apply_maskers, format_traceback

__all__ = ("StructuredFormatter",)


class StructuredFormatter(Formatter):
    __slots__ = ("exclude", "include", "rename", "sort_keys")

    def __init__(
        self,
        *,
        include: Iterable[str] | None = None,
        exclude: Iterable[str] | None = None,
        rename: dict[str, str] | None = None,
        sort_keys: bool = False,
    ) -> None:
        self.include = set(include) if include else None
        self.exclude = set(exclude or ())
        self.rename = rename or {}
        self.sort_keys = sort_keys

    def _build_dict(self, record: Record) -> dict[str, Any]:
        data = record.to_dict()
        data["exception_info"] = self._exception_dict(record)
        data = {key: value for key, value in data.items() if not key.startswith("_")}
        if self.include:
            data = {key: value for key, value in data.items() if key in self.include}
        data = {key: value for key, value in data.items() if key not in self.exclude}
        data = {self.rename.get(key, key): value for key, value in data.items()}
        return (
            dict(sorted(data.items(), key=lambda x: x[0])) if self.sort_keys else data
        )

    @staticmethod
    def _exception_dict(record: Record) -> dict[str, str] | None:
        exc_type, exc, _ = record.exception_info
        if exc_type is None:
            return None
        return {
            "type": exc_type.__name__,
            "message": apply_maskers(record, str(exc)),
            "traceback": format_traceback(record) or "",
        }

    @staticmethod
    def _default_serializer(  # ruff: ignore[too-many-return-statements]
        obj: Any,  # ruff: ignore[any-type]
        seen: frozenset[int] = frozenset(),
    ) -> Any:  # ruff: ignore[any-type]
        """Convert a value to plain types understood by JSON and YAML."""
        kind = type(obj)
        if kind is str or kind is int or kind is float or kind is bool or obj is None:
            return obj
        if isinstance(obj, bool):
            return obj
        if isinstance(obj, str):
            return f"{obj}"  # drop str subclass
        if isinstance(obj, int):
            return int(obj)
        if isinstance(obj, float):
            return float(obj)
        if isinstance(obj, (datetime, date, time)):
            return obj.isoformat()
        if not isinstance(obj, (dict, list, tuple, set, frozenset, Mapping)):
            return str(obj)
        if id(obj) in seen:
            return "<recursion>"
        seen |= {id(obj)}
        convert = StructuredFormatter._default_serializer
        if isinstance(obj, Mapping):
            return {str(key): convert(value, seen) for key, value in obj.items()}
        return [convert(item, seen) for item in obj]
