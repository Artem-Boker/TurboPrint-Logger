from __future__ import annotations

from re import IGNORECASE
from re import compile as re_compile
from typing import Any

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Processor

__all__ = ("SecurityProcessor",)
_DEFAULT_FIELD_PATTERNS = [
    r"api_key$",
    r"api_secret$",
    r"access_token$",
    r"refresh_token$",
    r"client_secret$",
    r"client_id$",
    r"password$",
    r"secret$",
    r"token$",
]


class SecurityProcessor(Processor):
    __slots__ = ("_compiled_patterns", "mask_char")
    rerun_at_end = True

    def __init__(
        self,
        sensitive_patterns: list[str] | None = None,
        mask_char: str = "*",
    ) -> None:
        self._compiled_patterns = [
            re_compile(pattern.strip(), IGNORECASE)
            for pattern in sensitive_patterns or _DEFAULT_FIELD_PATTERNS
        ]
        self.mask_char = mask_char

    def _mask_process(self, item: Any) -> Any:  # ruff: ignore[any-type]
        if isinstance(item, tuple) and hasattr(item, "_make"):  # namedtuple
            return item._make(self._mask_process(i) for i in item)
        if isinstance(item, (list, tuple, set, frozenset)):
            return type(item)([self._mask_process(i) for i in item])
        if isinstance(item, dict):
            masked: dict[Any, Any] = {}
            for key, value in item.items():
                stripped_key = key.strip() if isinstance(key, str) else key
                if any(
                    pattern.search(str(stripped_key))
                    for pattern in self._compiled_patterns
                ):
                    masked[stripped_key] = self.mask_char * len(str(value))
                else:
                    masked[stripped_key] = self._mask_process(value)
            return masked
        return item

    def start(self, record: Record) -> Record:
        masked_context = self._mask_process(record.context)
        masked_tags = self._mask_process(record.tags)

        masked_message = self._mask_process(record.message)

        record.context = masked_context
        record.tags = masked_tags
        record.message = masked_message

        return record
