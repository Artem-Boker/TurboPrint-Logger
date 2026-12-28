from __future__ import annotations

from traceback import format_exception

from turboprint_logger.core.record import Record

__all__ = ("apply_maskers", "format_traceback", "with_traceback")


def apply_maskers(record: Record, text: str) -> str:
    for mask in record._maskers:
        text = mask(text)
    return text


def format_traceback(record: Record) -> str | None:
    if record.exception_info[0] is None:
        return None
    text = "".join(format_exception(*record.exception_info)).rstrip()
    return apply_maskers(record, text)


def with_traceback(record: Record, text: str) -> str:
    trace = format_traceback(record)
    return f"{text}\n{trace}" if trace else text
