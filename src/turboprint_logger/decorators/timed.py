from __future__ import annotations

from collections.abc import AsyncIterator, Generator
from functools import wraps
from inspect import isasyncgenfunction, iscoroutinefunction, isgeneratorfunction
from string import Template
from time import perf_counter
from typing import Any, cast

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.logger import Logger
from turboprint_logger.decorators._callables import FuncT

__all__ = ("timed",)


class TimedDecorator:
    __slots__ = ("duration_round", "level", "logger", "message")

    def __init__(
        self,
        logger: str | Logger | None = None,
        level: LevelType = Level.EVENT,
        message: str = "${function} executed in ${duration}s",
        duration_round: int = 3,
    ) -> None:
        self.logger = (
            logger
            if isinstance(logger, Logger)
            else Logger.get_logger(logger or "root")
        )
        self.level = level
        self.message = Template(message)
        self.duration_round = duration_round

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(level={self.level})"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"logger={self.logger!r}, "
            f"level={self.level}, "
            f"message={self.message!r}, "
            f"duration_round={self.duration_round})"
        )

    def _done(self, func: FuncT, start: float) -> None:
        duration = perf_counter() - start
        self.logger.log(
            self.level,
            self.message.safe_substitute(
                function=func.__name__,
                duration=round(duration, self.duration_round),
            ),
        )

    def __call__(self, func: FuncT) -> FuncT:
        if isasyncgenfunction(func):

            @wraps(func)
            async def asyncgen_wrapper(*args, **kwargs) -> AsyncIterator[Any]:
                start = perf_counter()
                try:
                    async for item in func(*args, **kwargs):
                        yield item
                finally:
                    self._done(func, start)

            return cast(FuncT, asyncgen_wrapper)

        if isgeneratorfunction(func):

            @wraps(func)
            def gen_wrapper(*args, **kwargs) -> Generator[Any, Any, Any]:
                start = perf_counter()
                try:
                    return (yield from func(*args, **kwargs))  # ruff: ignore[return-in-generator]
                finally:
                    self._done(func, start)

            return cast(FuncT, gen_wrapper)

        if iscoroutinefunction(func):

            @wraps(func)
            async def async_wrapper(*args, **kwargs) -> Any:  # ruff: ignore[any-type]
                start = perf_counter()
                try:
                    return await func(*args, **kwargs)
                finally:
                    self._done(func, start)

            return cast(FuncT, async_wrapper)

        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:  # ruff: ignore[any-type]
            start = perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                self._done(func, start)

        return cast(FuncT, wrapper)


timed = TimedDecorator
