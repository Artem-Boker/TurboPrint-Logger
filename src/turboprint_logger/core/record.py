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
        _setmessage(self, message)
        _setlevel(self, level)
        _setlogger(self, logger)
        _setsequence_id(self, sequence_id)
        _setlogger_id(self, logger_id)
        _setfile(self, file)
        _setfunction(self, function)
        _setline(self, line)
        _setframe(self, _getframe(1) if frame is None else frame)
        _setdate_time(self, datetime.now(UTC) if date_time is None else date_time)
        _setcontext(self, {} if context is None else context)
        _settags(self, set() if tags is None else tags)
        _setflags(self, {} if flags is None else flags)
        _sethost_name(self, host_name)
        _setprocess_id(self, getpid() if process_id is None else process_id)
        _setthread_id(self, get_ident() if thread_id is None else thread_id)
        _setexception_info(self, exception_info)
        _set_maskers(self, _maskers)
        _set_record_mode(self, _record_mode)
        _set_trace(self, None)

    @property
    def enabled_flags(self) -> set[str]:
        return {name for name, enabled in self.flags.items() if enabled}

    @property
    def disabled_flags(self) -> set[str]:
        return {name for name, enabled in self.flags.items() if not enabled}

    @property
    def record_mode(self) -> Literal["readonly", "mutable"]:
        return self._record_mode

    def _lock(self) -> None:
        _set_record_mode(self, "readonly")
        _setcontext(self, MappingProxyType(self.context))
        _setflags(self, MappingProxyType(self.flags))
        _settags(self, frozenset(self.tags))

    def _unlock(self) -> None:
        _set_record_mode(self, "mutable")
        _setcontext(self, dict(self.context))
        _setflags(self, dict(self.flags))
        _settags(self, set(self.tags))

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


_setmessage = Record.message.__set__
_setlevel = Record.level.__set__
_setlogger = Record.logger.__set__
_setsequence_id = Record.sequence_id.__set__
_setlogger_id = Record.logger_id.__set__
_setfile = Record.file.__set__
_setfunction = Record.function.__set__
_setline = Record.line.__set__
_setframe = Record.frame.__set__
_setdate_time = Record.date_time.__set__
_setcontext = Record.context.__set__
_settags = Record.tags.__set__
_setflags = Record.flags.__set__
_sethost_name = Record.host_name.__set__
_setprocess_id = Record.process_id.__set__
_setthread_id = Record.thread_id.__set__
_setexception_info = Record.exception_info.__set__
_set_maskers = Record._maskers.__set__
_set_record_mode = Record._record_mode.__set__
_set_trace = Record._trace.__set__
