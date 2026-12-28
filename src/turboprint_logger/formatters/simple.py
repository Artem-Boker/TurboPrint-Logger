from __future__ import annotations

from collections.abc import Callable
from string import Template
from typing import Any

from colorama import Style

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Formatter
from turboprint_logger.utils.traceback import with_traceback

__all__ = ("SimpleFormatter",)

type _Getter = Callable[[SimpleFormatter, Record], Any]


def _date(formatter: SimpleFormatter, record: Record) -> str:
    value = record.date_time.date()
    if formatter.date_format:
        return value.strftime(formatter.date_format)
    return value.isoformat()


def _time(formatter: SimpleFormatter, record: Record) -> str:
    value = record.date_time.time()
    if formatter.time_format:
        return value.strftime(formatter.time_format)
    return value.isoformat()


_GETTERS: dict[str, _Getter] = {
    "message": lambda _, r: r.message,
    "level": lambda _, r: r.level,
    "level_name": lambda _, r: r.level.name,
    "level_value": lambda _, r: r.level.value,
    "level_emoji": lambda _, r: r.level.emoji,
    "logger": lambda _, r: r.logger,
    "logger_name": lambda _, r: r.logger.name,
    "date": _date,
    "time": _time,
    "datetime": lambda _, r: r.date_time,
    "sequence_id": lambda _, r: r.sequence_id,
    "logger_id": lambda _, r: r.logger_id,
    "context": lambda _, r: r.context,
    "tags": lambda _, r: r.tags,
    "flags": lambda _, r: r.flags,
    "file": lambda _, r: r.file,
    "function": lambda _, r: r.function,
    "line": lambda _, r: r.line,
}


class SimpleFormatter(Formatter):
    __slots__ = (
        "_compiled_for",
        "_fields",
        "_parsed",
        "_parts",
        "colored",
        "date_format",
        "show_traceback",
        "template",
        "time_format",
    )

    def __init__(
        self,
        template: str = "[${date} ${time}] ${logger_name} | ${level_name}: ${message}",
        date_format: str | None = None,
        time_format: str | None = None,
        *,
        colored: bool = False,
        show_traceback: bool = True,
    ) -> None:
        self.show_traceback = show_traceback
        self.template = Template(template)
        self._parsed: Template | None = None
        self._compiled_for: Template | None = None
        self._parts: tuple[tuple[str | None, str], ...] = ()
        self._fields: tuple[tuple[str, _Getter], ...] = ()
        self.date_format = date_format
        self.time_format = time_format
        self.colored = colored

    def _template_fields(self) -> tuple[Template, tuple[tuple[str, _Getter], ...]]:
        template = self.template
        if template is not self._parsed:
            self._fields = tuple(
                (name, _GETTERS[name])
                for name in template.get_identifiers()
                if name in _GETTERS
            )
            self._parsed = template
        return template, self._fields

    def _compile(self, template: Template) -> None:
        source, position = template.template, 0
        parts: list[tuple[str | None, str]] = []
        for match in template.pattern.finditer(source):
            parts.append((None, source[position : match.start()]))
            name = match["named"] or match["braced"]
            text = template.delimiter if match["escaped"] is not None else match[0]
            parts.append((name, text))
            position = match.end()
        parts.append((None, source[position:]))
        self._parts = tuple(p for p in parts if p != (None, ""))
        self._compiled_for = template

    def format(self, record: Record) -> str:
        template, fields = self._template_fields()
        if template is not self._compiled_for:
            self._compile(template)
        values = {name: getter(self, record) for name, getter in fields}
        output = "".join(
            text if name is None else str(values[name]) if name in values else text
            for name, text in self._parts
        )
        if self.show_traceback:
            output = with_traceback(record, output)

        return (
            f"{record.level.color}{output}{Style.RESET_ALL}" if self.colored else output
        )
