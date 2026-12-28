from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Generator
from functools import wraps
from inspect import isasyncgenfunction, iscoroutinefunction, isgeneratorfunction
from itertools import chain
from string import Template
from time import perf_counter
from typing import Any, cast

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.logger import Logger
from turboprint_logger.decorators._callables import FuncT
from turboprint_logger.utils.reserved import filter_reserved

__all__ = ("event",)


def _safe(parser: Callable[[Any], str], value: object) -> str:
    try:
        return parser(value)
    except Exception:  # ruff: ignore[catch-exception-or-base-exception]
        return f"<unprintable {type(value).__name__}>"


class EventDecorator:
    __slots__ = (
        "arg_parser",
        "default_context",
        "entry_message",
        "error_level",
        "exc_message",
        "exit_message",
        "level",
        "logger",
    )

    def __init__(  # ruff: ignore[too-many-parameters]
        self,
        logger: str | Logger | None = None,
        level: LevelType = Level.EVENT,
        error_level: LevelType = Level.ERROR,
        arg_parser: Callable[[Any], str] = repr,
        *,
        entry_message: str = "Calling ${function}(${args})",
        exit_message: str = "${function} returned ${result} in ${duration}s",
        exc_message: str = "${function} raised ${exception} in ${duration}s",
        **default_context,
    ) -> None:
        self.logger = (
            logger
            if isinstance(logger, Logger)
            else Logger.get_logger(logger or "root")
        )
        self.level = level
        self.error_level = error_level
        self.arg_parser = arg_parser
        self.entry_message = Template(entry_message)
        self.exit_message = Template(exit_message)
        self.exc_message = Template(exc_message)
        self.default_context = default_context

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(level={self.level})"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"logger={self.logger!r}, "
            f"level={self.level}, "
            f"error_level={self.error_level}, "
            f"default_context={self.default_context!r})"
        )

    def _build_entry_extra(
        self,
        func: FuncT,  # pyright: ignore[reportInvalidTypeVarUse]
        args: tuple[Any],
        kwargs: dict[str, Any],
    ) -> dict[str, Any]:
        arg_parts = chain(
            (_safe(self.arg_parser, arg) for arg in args),
            (f"{key}={_safe(self.arg_parser, value)}" for key, value in kwargs.items()),
        )
        return filter_reserved({
            **self.default_context,
            "event": "entry",
            "function": func.__name__,
            "args": ", ".join(arg_parts),
        })

    def _build_exit_extra(
        self,
        func: FuncT,  # pyright: ignore[reportInvalidTypeVarUse]
        duration: float,
        result: Any,  # ruff: ignore[any-type]
    ) -> dict[str, Any]:
        return filter_reserved({
            **self.default_context,
            "event": "exit",
            "function": func.__name__,
            "duration": str(round(duration, 3)),
            "result": _safe(repr, result),
        })

    def _build_exc_extra(
        self,
        func: FuncT,  # pyright: ignore[reportInvalidTypeVarUse]
        duration: float,
        exc: BaseException,
    ) -> dict[str, Any]:
        return filter_reserved({
            **self.default_context,
            "event": "exception",
            "function": func.__name__,
            "duration": str(round(duration, 3)),
            "exception": repr(exc),
        })

    def _emit(self, level: LevelType, template: Template, extra: dict) -> None:
        self.logger.log(level, template.safe_substitute(**extra), context=extra)

    def _enter(self, func: FuncT, args: tuple, kwargs: dict) -> float:
        extra = self._build_entry_extra(func, args, kwargs)
        self._emit(self.level, self.entry_message, extra)
        return perf_counter()

    def _failed(self, func: FuncT, start: float, exc: BaseException) -> None:
        extra = self._build_exc_extra(func, perf_counter() - start, exc)
        self._emit(self.error_level, self.exc_message, extra)

    def _exit(self, func: FuncT, start: float, result: object) -> None:
        extra = self._build_exit_extra(func, perf_counter() - start, result)
        self._emit(self.level, self.exit_message, extra)

    def __call__(self, func: FuncT) -> FuncT:  # ruff: ignore[complex-structure]
        if isasyncgenfunction(func):

            @wraps(func)
            async def asyncgen_wrapper(*args, **kwargs) -> AsyncIterator[Any]:
                start = self._enter(func, args, kwargs)
                try:
                    async for item in func(*args, **kwargs):
                        yield item
                except Exception as exc:
                    self._failed(func, start, exc)
                    raise
                self._exit(func, start, None)

            return cast(FuncT, asyncgen_wrapper)

        if isgeneratorfunction(func):

            @wraps(func)
            def gen_wrapper(*args, **kwargs) -> Generator[Any, Any, Any]:
                start = self._enter(func, args, kwargs)
                try:
                    result = yield from func(*args, **kwargs)
                except Exception as exc:
                    self._failed(func, start, exc)
                    raise
                self._exit(func, start, result)
                return result  # ruff: ignore[return-in-generator]

            return cast(FuncT, gen_wrapper)

        if iscoroutinefunction(func):

            @wraps(func)
            async def async_wrapper(*args, **kwargs) -> Any:  # ruff: ignore[any-type]
                start = self._enter(func, args, kwargs)
                try:
                    result = await func(*args, **kwargs)
                except Exception as exc:
                    self._failed(func, start, exc)
                    raise
                self._exit(func, start, result)
                return result

            return cast(FuncT, async_wrapper)

        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:  # ruff: ignore[any-type]
            start = self._enter(func, args, kwargs)
            try:
                result = func(*args, **kwargs)
            except Exception as exc:
                self._failed(func, start, exc)
                raise
            self._exit(func, start, result)
            return result

        return cast(FuncT, wrapper)


event = EventDecorator
