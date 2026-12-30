from __future__ import annotations

import os

__all__ = ("read_state", "write_state")


def read_state(fd: int) -> list[float]:
    os.lseek(fd, 0, os.SEEK_SET)
    try:
        return [float(item) for item in os.read(fd, 128).split()]
    except ValueError:
        return []


def write_state(fd: int, *values: float) -> None:
    os.lseek(fd, 0, os.SEEK_SET)
    os.ftruncate(fd, 0)
    os.write(fd, " ".join(map(repr, values)).encode())
