from __future__ import annotations

from typing import Any

from turboprint_logger.managers._mixins import MappingMixin
from turboprint_logger.utils.normalizers import normalize_context_key

__all__ = ("ContextManager",)


class ContextManager(MappingMixin[Any]):
    __slots__ = ()
    _normalize_key = staticmethod(normalize_context_key)

    def __init__(self, **items: Any) -> None:  # ruff: ignore[any-type]
        super().__init__("turboprint_context", {})
        self._var.set(self._prepare(items))

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(items={self.keys()})"
