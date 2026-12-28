from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar

from turboprint_logger.translate.base import SUPPORTED_LOCALES, normalize_locale

__all__ = ("LocaleManager",)
_language: ContextVar[SUPPORTED_LOCALES] = ContextVar("language", default="en")


class LocaleManager:
    @classmethod
    def get(cls) -> SUPPORTED_LOCALES:
        return _language.get()

    @classmethod
    def set(cls, language: str) -> None:
        _language.set(normalize_locale(language))

    @classmethod
    @contextmanager
    def temporary(cls, item: str):  # ruff: ignore[missing-return-annotation-for-class-method]
        token = _language.set(normalize_locale(item))
        try:
            yield
        finally:
            _language.reset(token)

    def __str__(self) -> str:
        return self.get()

    def __repr__(self) -> str:
        return f'{self.__class__.__name__}(locale="{self.get()}")'
