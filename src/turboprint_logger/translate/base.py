from __future__ import annotations

from functools import cache
from json import loads
from pathlib import Path
from string import Template
from typing import Literal

from turboprint_logger.exceptions.validation import (
    TranslationKeyError,
    UnsupportedLanguageError,
)

__all__ = ("SUPPORTED_LOCALES", "normalize_locale", "t")
SUPPORTED_LOCALES = Literal["ru", "en"]


def normalize_locale(locale: str) -> SUPPORTED_LOCALES:
    code = locale.strip().replace("-", "_").split("_", maxsplit=1)[0].lower()
    if code not in SUPPORTED_LOCALES.__args__:
        msg = f"{_own_error('locale_not_supported')}: {locale!r}"
        raise UnsupportedLanguageError(msg)
    return code  # ty: ignore[invalid-explicit-return]


def _get_translation_files(locale: str) -> list[str]:
    translate_directory = Path(__file__).parent
    supported_locales = [
        el.name.strip().lower()
        for el in translate_directory.iterdir()
        if el.is_dir() and not el.name.strip().startswith("_")
    ]
    if locale not in supported_locales:
        msg = _own_error("locale_not_supported")
        raise UnsupportedLanguageError(msg)
    return [
        el.name.strip().removesuffix(".json").lower()
        for el in (translate_directory / locale).iterdir()
        if el.is_file()
        and not el.name.strip().startswith("_")
        and el.name.strip().endswith(".json")
    ]


@cache
def _get_file_translates(locale: SUPPORTED_LOCALES, file_name: str) -> dict[str, str]:
    translate_directory = Path(__file__).parent
    file_path = translate_directory / locale / f"{file_name}.json"
    file_translates = loads(file_path.read_bytes())
    if not isinstance(file_translates, dict):
        msg = _own_error("invalid_file_format")
        raise UnsupportedLanguageError(msg)
    return file_translates


def _current_locale() -> SUPPORTED_LOCALES:
    from turboprint_logger.managers.locale import LocaleManager  # ruff: ignore[import-outside-top-level]

    return LocaleManager.get()


def _own_error(key: str) -> str:
    directory = Path(__file__).parent / _current_locale()
    try:
        return loads((directory / "translate.json").read_bytes())[key]
    except (OSError, ValueError, KeyError, TypeError):
        return key


def t(key: str, locale: str | None = None, /, **kwargs: object) -> str:
    keys = key.strip().split(".")
    locale = normalize_locale(locale or _current_locale())
    if len(keys) != 2:  # ruff: ignore[magic-value-comparison]
        msg = _own_error("invalid_key_format")
        raise TranslationKeyError(msg)
    filename = keys[0].strip().lower()
    supported_file_names = _get_translation_files(locale)
    if filename not in supported_file_names:
        msg = _own_error("file_not_supported")
        raise TranslationKeyError(msg)
    key = keys[1].strip().lower()
    file_translates = _get_file_translates(locale, filename)
    if key not in file_translates:
        msg = _own_error("key_not_found")
        raise TranslationKeyError(msg)
    translated = Template(file_translates[key])
    return translated.safe_substitute(kwargs)
