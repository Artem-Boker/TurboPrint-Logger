from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field, fields, replace
from datetime import UTC, datetime
from os import getpid
from socket import gethostname
from sys import _getframe  # ruff: ignore[import-private-name]
from threading import get_ident
from types import FrameType, MappingProxyType, TracebackType
from typing import TYPE_CHECKING, Any, Literal

from turboprint_logger.exceptions.core import RecordMutationError
from turboprint_logger.translate import t

if TYPE_CHECKING:
    from turboprint_logger.core.levels import LevelType
    from turboprint_logger.core.logger import Logger

__all__ = ("Record",)

_HOSTNAME = gethostname()
_FIELD_NAMES: tuple[str, ...] | None = None
type ExcInfo = (
    tuple[type[BaseException], BaseException, TracebackType] | tuple[None, None, None]
)
_MUTABLE_FIELDS: frozenset[str] = frozenset({
    "message",
    "level",
    "context",
    "tags",
    "flags",
    "exception_info",
    "_maskers",
})


@dataclass(slots=True)
class Record:
    message: str
    level: LevelType
    logger: Logger
    sequence_id: int
    logger_id: int
    file: str
    function: str
    line: int
    frame: FrameType = field(default_factory=_getframe)
    date_time: datetime = field(default_factory=lambda: datetime.now(UTC))
    context: dict[str, Any] = field(default_factory=dict)
    tags: set[str] = field(default_factory=set)
    flags: dict[str, bool] = field(default_factory=dict)
    host_name: str = field(default=_HOSTNAME)
    process_id: int = field(default_factory=getpid)
    thread_id: int = field(default_factory=get_ident)
    exception_info: ExcInfo = field(default=(None, None, None))
    _maskers: tuple[Callable[[str], str], ...] = field(default=())
    _record_mode: Literal["readonly", "mutable"] = field(default="readonly")

    _trace: tuple[ExcInfo, tuple, str] | None = field(
        default=None, init=False, repr=False, compare=False
    )

    def __init__(  # ruff: ignore[too-many-parameters, too-many-positional-parameters]
        self,
        message: str,
        level: LevelType,
        logger: Logger,
        sequence_id: int,
        logger_id: int,
        file: str,
        function: str,
        line: int,
        frame: FrameType | None = None,
        date_time: datetime | None = None,
        context: dict[str, Any] | None = None,
        tags: set[str] | None = None,
        flags: dict[str, bool] | None = None,
        host_name: str = _HOSTNAME,
        process_id: int | None = None,
        thread_id: int | None = None,
        exception_info: ExcInfo = (None, None, None),
        _maskers: tuple[Callable[[str], str], ...] = (),
        _record_mode: Literal["readonly", "mutable"] = "readonly",
    ) -> None:
        init = object.__setattr__
        init(self, "message", message)
        init(self, "level", level)
        init(self, "logger", logger)
        init(self, "sequence_id", sequence_id)
        init(self, "logger_id", logger_id)
        init(self, "file", file)
        init(self, "function", function)
        init(self, "line", line)
        init(self, "frame", _getframe(1) if frame is None else frame)
        init(self, "date_time", datetime.now(UTC) if date_time is None else date_time)
        init(self, "context", {} if context is None else context)
        init(self, "tags", set() if tags is None else tags)
        init(self, "flags", {} if flags is None else flags)
        init(self, "host_name", host_name)
        init(self, "process_id", getpid() if process_id is None else process_id)
        init(self, "thread_id", get_ident() if thread_id is None else thread_id)
        init(self, "exception_info", exception_info)
        init(self, "_maskers", _maskers)
        init(self, "_record_mode", _record_mode)
        init(self, "_trace", None)

    @property
    def enabled_flags(self) -> set[str]:
        return {name for name, enabled in self.flags.items() if enabled}

    @property
    def disabled_flags(self) -> set[str]:
        return {name for name, disabled in self.flags.items() if not disabled}

    @property
    def record_mode(self) -> Literal["readonly", "mutable"]:
        return self._record_mode

    def _lock(self) -> None:
        object.__setattr__(self, "_record_mode", "readonly")  # ruff: ignore[unnecessary-dunder-call]
        object.__setattr__(self, "context", MappingProxyType(self.context))  # ruff: ignore[unnecessary-dunder-call]
        object.__setattr__(self, "flags", MappingProxyType(self.flags))  # ruff: ignore[unnecessary-dunder-call]
        object.__setattr__(self, "tags", frozenset(self.tags))  # ruff: ignore[unnecessary-dunder-call]

    def _unlock(self) -> None:
        object.__setattr__(self, "_record_mode", "mutable")  # ruff: ignore[unnecessary-dunder-call]
        object.__setattr__(self, "context", dict(self.context))  # ruff: ignore[unnecessary-dunder-call]
        object.__setattr__(self, "flags", dict(self.flags))  # ruff: ignore[unnecessary-dunder-call]
        object.__setattr__(self, "tags", set(self.tags))  # ruff: ignore[unnecessary-dunder-call]

    def copy(self) -> Record:
        duplicate = replace(
            self,
            context=self.context.copy(),
            tags=self.tags.copy(),
            flags=self.flags.copy(),
            exception_info=tuple(self.exception_info),
        )
        if duplicate.record_mode == "readonly":
            duplicate._lock()
        return duplicate

    def to_dict(self) -> dict[str, Any]:
        global _FIELD_NAMES  # ruff: ignore[global-statement]
        if _FIELD_NAMES is None:
            _FIELD_NAMES = tuple(f.name for f in fields(self) if f.name != "_trace")
        return {name: getattr(self, name) for name in _FIELD_NAMES}

    def __setattr__(self, name: str, value: object) -> None:
        if name == "_record_mode":
            if value not in {"readonly", "mutable"}:
                msg = t("record.invalid_mode", value=value)
                raise ValueError(msg)
            object.__setattr__(self, name, value)
            return

        if getattr(self, "_record_mode", None) is None:
            object.__setattr__(self, name, value)
            return

        if self.record_mode == "readonly":
            msg = t("record.read_only", name=repr(name))
            raise RecordMutationError(msg)
        if name not in _MUTABLE_FIELDS:
            msg = t("record.immutable_field", name=repr(name))
            raise RecordMutationError(msg)
        object.__setattr__(self, name, value)

    def __copy__(self) -> Record:
        return self.copy()

    def __deepcopy__(self, memo: object) -> Record:
        return self.copy()

    def __str__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"message={self.message}, "
            f"level={self.level}, "
            f"logger={self.logger})"
        )

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"message={self.message}, "
            f"level={self.level!r}, "
            f"logger={self.logger!r}, "
            f"sequence_id={self.sequence_id}, "
            f"logger_id={self.logger_id}, "
            f"context_keys={tuple(self.context.keys())}, "
            f"tags={tuple(self.tags)}, "
            f"enabled_flags={self.enabled_flags}, "
            f"disabled_flags={self.disabled_flags}, "
            f"file={self.file}, "
            f"function={self.function}, "
            f"line={self.line}, "
            f"host_name={self.host_name!r}, "
            f"process_id={self.process_id}, "
            f"thread_id={self.thread_id}, "
            f"exception_info={self.exception_info})"
        )
