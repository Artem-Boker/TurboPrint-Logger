from __future__ import annotations

from collections.abc import Callable
from contextvars import copy_context
from functools import wraps

__all__ = ("in_current_context",)


def in_current_context[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    context = copy_context()

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return context.copy().run(func, *args, **kwargs)

    return wrapper
