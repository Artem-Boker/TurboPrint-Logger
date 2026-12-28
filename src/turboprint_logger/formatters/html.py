from __future__ import annotations

from collections.abc import Iterable, Mapping
from functools import lru_cache
from typing import Literal

from markupsafe import escape

from turboprint_logger.core.record import Record
from turboprint_logger.formatters.json import JSONFormatter
from turboprint_logger.formatters.structured import StructuredFormatter

__all__ = ("HTMLFormatter",)

_escape_key = lru_cache(maxsize=256)(lambda key: str(escape(key)))


class HTMLFormatter(StructuredFormatter):
    __slots__ = ("exclude", "include", "rename", "sort_keys", "template")

    def __init__(
        self,
        template: Literal["pre", "table"] = "table",
        *,
        include: Iterable[str] | None = None,
        exclude: Iterable[str] | None = None,
        rename: dict[str, str] | None = None,
        sort_keys: bool = False,
    ) -> None:
        super().__init__(
            include=include, exclude=exclude, rename=rename, sort_keys=sort_keys
        )
        self.template = template

    def format(self, record: Record) -> str:
        data = self._build_dict(record)
        if self.template == "table":
            exception_key = self.rename.get("exception_info", "exception_info")
            rows = "".join(
                self._row(key, value, is_trace=key == exception_key)
                for key, value in data.items()
            )
            return f"<table>{rows}</table>"
        data = JSONFormatter().format(record)
        return f"<pre>{escape(str(data))!s}</pre>"

    @staticmethod
    def _row(key: str, value: object, *, is_trace: bool) -> str:
        if is_trace and isinstance(value, dict):
            cell = f"<pre>{escape(value['traceback'])!s}</pre>"
        else:
            if isinstance(value, Mapping):
                value = dict(value)
            cell = str(escape(str(value)))
        return f"<tr><th>{_escape_key(key)}</th><td>{cell}</td></tr>"
