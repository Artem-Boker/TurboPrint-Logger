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
    info, maskers = record.exception_info, record._maskers
    cached = record._trace
    if cached and cached[0] is info and cached[1] is maskers:
        return cached[2]
    text = apply_maskers(record, "".join(format_exception(*info)).rstrip())
    object.__setattr__(record, "_trace", (info, maskers, text))  # ruff: ignore[unnecessary-dunder-call]
    return text


def with_traceback(record: Record, text: str) -> str:
    trace = format_traceback(record)
    return f"{text}\n{trace}" if trace else text
