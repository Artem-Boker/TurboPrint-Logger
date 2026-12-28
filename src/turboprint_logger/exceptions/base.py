from __future__ import annotations

__all__ = ("LibraryImportError", "TurboPrintException")


class TurboPrintException(Exception):
    """Base excepttion for all TurboPrint exceptions."""


class LibraryImportError(TurboPrintException, ImportError):
    """Library not found."""
