from __future__ import annotations

from turboprint_logger.exceptions.handlers import InvalidRotationLimitError
from turboprint_logger.translate import t

__all__ = ("check_rotation_limit",)


def check_rotation_limit(name: str, value: object) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        msg = t("handlers.invalid_rotation_limit", name=name, value=repr(value))
        raise InvalidRotationLimitError(msg)
