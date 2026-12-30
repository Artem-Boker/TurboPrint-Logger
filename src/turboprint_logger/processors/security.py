from __future__ import annotations

from re import IGNORECASE, Match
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
    r"apikey$",
    r"пароль$",
]
_QUOTED = r""""(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'"""
_PAIR = re_compile(
    r"""(?<![\w.-])(?P<key>[^\W\d][\w.-]*)(?=(?P<sep>["']?[ \t]*[:=][ \t]*"""
    r"""(?:(?:Bearer|Basic|Token)[ \t]+)?)"""
    rf"""(?P<value>[bru]?(?:{_QUOTED})|\$\{{\w*\}}|\[[^\]\n]*\]|\([^)\n]*\)"""
    r"""|[^\s,;"'<>()\[\]{}]+))""",
    IGNORECASE,
)
# --password hunter2
_CLI_FLAG = re_compile(
    rf"""(?<!\S)--?(?P<key>[^\W\d][\w-]*)[ \t]+(?P<value>{_QUOTED}|[^\s"'-]\S*)"""
)
# <password>hunter2</password>
_XML = re_compile(r"<(?P<key>[\w.-]+)>(?P<value>[^<\n]+)</(?P=key)>")
_AUTH_HEADER = re_compile(
    r"""\bAuthorization["']?[ \t]*[:=][ \t]*["']?"""
    r"""(?:Basic|Token|ApiKey)[ \t]+([^\s"',;]+)""",
    IGNORECASE,
)
_BEARER = re_compile(r"\bBearer[ \t]+(?=[\w~+/=-]*[\d.])([\w.~+/=-]{8,})", IGNORECASE)
_CACHE_LIMIT = 1024
_CAMEL = re_compile(r"(?<=[a-z0-9])(?=[A-Z])")
# до последней @: в пароле может быть сама @
_URL_PASSWORD = re_compile(r"://[^/\s:@?#]*:([^/\s?#]+)@")


class SecurityProcessor(Processor):
    __slots__ = ("_cache", "_compiled_patterns", "mask_char", "mask_message")
    rerun_at_end = True

    def __init__(
        self,
        sensitive_patterns: list[str] | None = None,
        mask_char: str = "*",
        *,
        mask_message: bool = True,
    ) -> None:
        self.mask_message = mask_message
        self._cache: dict[str, bool] = {}
        self._compiled_patterns = [
            re_compile(pattern.strip(), IGNORECASE)
            for pattern in sensitive_patterns or _DEFAULT_FIELD_PATTERNS
        ]
        self.mask_char = mask_char

    def _mask_process(self, item: Any) -> Any:  # ruff: ignore[any-type]
        kind = type(item)
        if kind is str or kind is int or kind is float or kind is bool or item is None:
            return item
        if isinstance(item, tuple) and hasattr(item, "_make"):  # namedtuple
            return item._make(self._mask_process(i) for i in item)
        if isinstance(item, (list, tuple, set, frozenset)):
            return type(item)([self._mask_process(i) for i in item])
        if isinstance(item, dict):
            masked: dict[Any, Any] = {}
            for key, value in item.items():
                stripped_key = key.strip() if isinstance(key, str) else key
                if self._is_sensitive(str(stripped_key)):
                    masked[stripped_key] = self.mask_char * len(str(value))
                else:
                    masked[stripped_key] = self._mask_process(value)
            return masked
        return item

    def _is_sensitive(self, key: str) -> bool:
        result = self._cache.get(key)
        if result is None:
            variants = {key, key.replace("-", "_"), _CAMEL.sub("_", key)}
            result = any(p.search(v) for p in self._compiled_patterns for v in variants)
            if len(self._cache) < _CACHE_LIMIT:
                self._cache[key] = result
        return result

    def mask_text(self, text: str) -> str:
        if not any(c in text for c in "=:<-") and "bearer" not in text.lower():
            return text
        spans: list[tuple[int, int]] = []
        match: Match[str]
        for pattern in (_PAIR, _CLI_FLAG, _XML):
            for match in pattern.finditer(text):
                if not self._is_sensitive(match["key"]):
                    continue
                start, end = match.span("value")
                value = match["value"]
                if value[-1] in "\"'" and (quote := value.find(value[-1])) <= 1:
                    start, end = start + quote + 1, end - 1
                elif text[: match.start("key")].endswith(("?", "&")):
                    end = start + len(value.split("&", 1)[0])
                spans.append((start, end))
        for pattern in (_AUTH_HEADER, _BEARER, _URL_PASSWORD):
            spans.extend(m.span(1) for m in pattern.finditer(text))
        chars = list(text)
        for start, end in spans:
            chars[start:end] = self.mask_char * (end - start)
        return "".join(chars)

    def start(self, record: Record) -> Record:
        masked_context = self._mask_process(record.context)
        masked_tags = self._mask_process(record.tags)

        record.context = masked_context
        record.tags = masked_tags
        if self.mask_message:
            record.message = self.mask_text(record.message)
            if self.mask_text not in record._maskers:
                record._maskers = (*record._maskers, self.mask_text)

        return record
