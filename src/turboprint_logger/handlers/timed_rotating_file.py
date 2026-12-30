from __future__ import annotations

from contextlib import suppress
from datetime import UTC
from datetime import datetime as dt
from datetime import timedelta as td
from gzip import open as gzip_open
from pathlib import Path
from shutil import copyfileobj
from time import time
from typing import Literal

from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.record import Record
from turboprint_logger.exceptions.handlers import InvalidWhenError
from turboprint_logger.handlers._multiprocess import read_state, write_state
from turboprint_logger.handlers._validation import check_rotation_limit
from turboprint_logger.handlers.file import FileHandler
from turboprint_logger.interfaces import Filter, Formatter
from turboprint_logger.translate import t
from turboprint_logger.utils.filelock import file_lock

__all__ = ("TimedRotatingFileHandler",)


class TimedRotatingFileHandler(FileHandler):
    __slots__ = (
        "_rollover_at",
        "_rotation_seconds",
        "backup_count",
        "compress",
        "interval",
        "multiprocess",
        "when",
    )

    def __init__(  # ruff: ignore[too-many-parameters]
        self,
        file_path: str | Path,
        level: LevelType = Level.NOTSET,
        formatter: Formatter | None = None,
        filters: list[Filter] | None = None,
        *,
        separator: str = "\n",
        buffer_size: int | None = None,
        encoding: str = "utf-8",
        truncate_on_open: bool = False,
        compress: bool = True,
        when: Literal["S", "M", "H", "D", "MIDNIGHT", "W"] = "H",
        interval: int = 1,
        backup_count: int = 1,
        multiprocess: bool = False,
    ) -> None:
        check_rotation_limit("backup_count", backup_count)
        path = Path(file_path)
        mtime = None
        if path.is_file() and path.stat().st_size:
            mtime = path.stat().st_mtime
        self.multiprocess = multiprocess
        super().__init__(
            file_path=file_path,
            level=level,
            formatter=formatter,
            filters=filters,
            separator=separator,
            buffer_size=buffer_size,
            encoding=encoding,
            truncate_on_open=truncate_on_open,
        )
        self.compress = compress
        self.when = when.strip()
        self.interval = max(1, interval)
        self.backup_count = backup_count
        self._rotation_seconds = self._get_rotation_seconds()
        self._rollover_at = self._compute_rollover(mtime)
        if multiprocess:
            self._release_file()
            self.mode = "a"

    def _get_rotation_seconds(self) -> int:
        multipliers = {
            "S": 1,
            "M": 60,
            "H": 60 * 60,
            "D": 60 * 60 * 24,
            "MIDNIGHT": 86400,
            "W": 60 * 60 * 24 * 7,
        }
        key = self.when.strip().upper()
        if key not in multipliers:
            msg = t("handlers.invalid_when", when=self.when)
            raise InvalidWhenError(msg)
        return multipliers[key] * self.interval

    def _compute_rollover(self, since: float | None = None) -> float:
        if self.when.strip().upper() == "MIDNIGHT":
            now = dt.now(UTC) if since is None else dt.fromtimestamp(since, UTC)
            tomorrow = (now + td(days=1)).replace(
                hour=0,
                minute=0,
                second=0,
                microsecond=0,
            )
            return tomorrow.timestamp()
        seconds = self._get_rotation_seconds()
        return time() + seconds if since is None else (since // seconds + 1) * seconds

    def _should_rotate(self) -> bool:
        return time() >= self._rollover_at

    def _rotated_path(self, number: int) -> Path:
        path = Path(self.file_path)
        new_name = f"{path.stem}.{number}{path.suffix}"
        return path.parent / new_name

    @staticmethod
    def _compressed_path(path: Path) -> Path:
        return path.with_suffix(f"{path.suffix}.gz")

    def _rotate(self) -> None:
        with self._lock:
            for i in range(self.backup_count - 1, 0, -1):
                src = self._rotated_path(i)
                dst = self._rotated_path(i + 1)
                src_gz = self._compressed_path(src)
                dst_gz = self._compressed_path(dst)
                if src_gz.exists():
                    with suppress(OSError):
                        src_gz.replace(dst_gz)
                elif src.exists():
                    with suppress(OSError):
                        src.replace(dst)

            src = Path(self.file_path)
            dst = self._rotated_path(1)
            if src.exists():
                with suppress(OSError):
                    src.replace(dst)

            if self.compress and dst.exists():
                compressed_path = self._compressed_path(dst)
                try:
                    with (
                        dst.open("rb") as f_in,
                        gzip_open(compressed_path, "wb") as f_out,
                    ):
                        copyfileobj(f_in, f_out)
                    dst.unlink(missing_ok=True)
                except Exception:  # ruff: ignore[catch-exception-or-base-exception]
                    with suppress(OSError):
                        compressed_path.unlink(missing_ok=True)

    def _schedule_flush(self) -> None:
        if not self.multiprocess:
            super()._schedule_flush()

    def reopen(self) -> None:
        if not self.multiprocess:
            super().reopen()
            return
        with self._lock:
            self._closed = False

    def _release_file(self) -> None:
        if self._file and not self._file.closed:
            self._file.close()
        self._file = None

    def _append(self, line: str) -> None:
        self._open_file()
        try:
            self._file.write(line)  # ty: ignore[missing-union-attribute]
        finally:
            self._release_file()

    def _write_shared(self, record: Record) -> None:
        formatter = self.formatter or record.logger.formatter.get()
        line = formatter.format(record) + self.separator
        with file_lock(Path(self.file_path)) as fd:
            state = read_state(fd)
            self._rollover_at = state[0] if state else self._rollover_at
            if self._should_rotate():
                self._rotate()
                self._rollover_at = self._compute_rollover()
            self._append(line)
            write_state(fd, self._rollover_at)

    def _write(self, record: Record) -> None:
        with self._lock:
            if self.multiprocess:
                self._write_shared(record)
                return
            if self._should_rotate():
                self.close()
                self._rotate()
                with self._lock:
                    self._open_file()
                    self._closed = False
                    self._schedule_flush()
                self._rollover_at = self._compute_rollover()

            super()._write(record)
