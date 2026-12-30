# Handlers

A **handler** decides *where* to send a record: to the screen, to a file, to your
function. One logger can have several.

## Common to all

| Parameter | Meaning |
| ----------- | ------------------------------------------------------ |
| `level` | the handler's own threshold (default `NOTSET`: all) |
| `formatter` | how to format the line; without it the logger's format |
| `filters` | filters of this handler only |

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.filters import TagFilter
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log = get_logger("app")
handler = StreamHandler(
    level=Level.WARNING,
    formatter=SimpleFormatter("!! ${message}"),
    filters=[TagFilter(exclude=["noise"])],
)
log.handlers.clear()
log.handlers.add(handler)

log.info("below the threshold")
log.error("noise", tags=["noise"])
log.error("important")

log.handlers.remove(handler)   # remove from the list
handler.close()                # and close separately
```

Output:

```text
!! important
```

An error inside one handler is printed to `stderr` and does not affect the
others.

> The color of the default output is set by the formatter of the handler itself,
> so `log.formatter.set(...)` does not affect it. To change the look, clear
> `log.handlers` and add your own handler.

## Which to choose

| You need to | Class |
| --------------------------------- | -------------------------- |
| Write to the screen | `StreamHandler` |
| Write to the screen in batches | `BufferedStreamHandler` |
| Write to a file | `FileHandler` |
| Write to a file and flush at once | `SafeFileHandler` |
| Start a new file by size | `RotatingFileHandler` |
| Start a new file by time | `TimedRotatingFileHandler` |
| Send different records elsewhere | `RoutedHandler` |
| Call your function | `CallbackHandler` |
| Write nowhere | `NullHandler` |

## StreamHandler

`StreamHandler(stream=sys.stdout, level, formatter, filters, end="\n")`. Writes
immediately to a stream: the screen or any object with a `write` method.

```python
import io

from turboprint_logger import get_logger
from turboprint_logger.formatters import PlainFormatter
from turboprint_logger.handlers import StreamHandler

buffer = io.StringIO()
log = get_logger("app")
log.handlers.clear()
log.handlers.add(StreamHandler(buffer, formatter=PlainFormatter(), end="; "))

log.info("one")
log.info("two")
print(repr(buffer.getvalue()))
```

Output:

```text
'one; two; '
```

## BufferedStreamHandler

Accumulates messages and writes them in a batch: when `buffer_size` of them have
gathered, `flush_interval` seconds have passed, or `flush()` / `close()` is
called.

`BufferedStreamHandler(stream=sys.stdout, buffer_size=1000, flush_interval=60, ...)`

After `close()` new records are dropped with a message to `stderr`. When removing
the handler, call `close()`: by itself it will not be released and will not write
out the buffer until the program ends.

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import BufferedStreamHandler

log = get_logger("app")
log.handlers.clear()
handler = BufferedStreamHandler(buffer_size=10, flush_interval=30)
log.handlers.add(handler)

log.info("in the buffer")
print("nothing written yet")
log.flush()
handler.close()
```

Output:

```text
nothing written yet
[date time] app | INFO: in the buffer
```

## FileHandler

Appends records to a file and creates missing folders itself.

| Parameter | Default | Meaning |
| ------------------ | --------- | -------------------------------------------------------- |
| `file_path` | required | path to the file |
| `separator` | `"\n"` | what to put after a record |
| `buffer_size` | `None` | `None`: system buffer, `1`: line by line, larger: bytes |
| `flush_interval` | `60` | how often to flush the buffer, seconds |
| `encoding` | `"utf-8"` | encoding |
| `truncate_on_open` | `False` | clear the file on opening |

```python
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.formatters import PlainFormatter
from turboprint_logger.handlers import FileHandler

handler = FileHandler(
    "logs/app.log", formatter=PlainFormatter(), buffer_size=1, truncate_on_open=True
)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)

log.info("first")
log.info("second")
handler.flush()
print(Path("logs/app.log").read_text(encoding="utf-8"), end="")

handler.close()
handler.reopen()          # open again (the file is not cleared)
log.info("third")
handler.close()
print(Path("logs/app.log").read_text(encoding="utf-8"), end="")
```

Output:

```text
first
second
first
second
third
```

After `close()` new records are not written: a message about a closed file
appears in `stderr`. If writing fails, the handler reopens the file once and
retries.

## SafeFileHandler

A subclass of `FileHandler` that calls `flush()` after every record. Use it when records
must reach the file immediately, for example before a possible crash of the program.

The parameters are the same as for `FileHandler`. No flush timer is started, so
`flush_interval` has no effect (but it must still be a positive number).

`flush()` hands the data to the operating system but does not call `fsync`: the last
records may be lost on a power failure or a system crash. Flushing after every record
makes writing slower than buffered writing.

```python
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.formatters import PlainFormatter
from turboprint_logger.handlers import SafeFileHandler

handler = SafeFileHandler(
    "logs/safe.log", formatter=PlainFormatter(), truncate_on_open=True
)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)

log.info("first")
log.info("second")
print(Path("logs/safe.log").read_text(encoding="utf-8"), end="")   # already in the file, no flush()
handler.close()
```

Output:

```text
first
second
```

## RotatingFileHandler

**Rotation** is when a full file is put aside into an archive and a new one is
started, so that the log does not grow endlessly.

| Parameter | Default | Meaning |
| -------------- | ------- | -------------------------- |
| `max_bytes` | `None` | size limit |
| `max_lines` | `None` | line count limit |
| `backup_count` | `1` | how many archives to keep |
| `compress` | `True` | compress archives to `.gz` |

At least one of `max_bytes`, `max_lines` is required. The `multiprocess`
parameter is described [below](#multiple-processes-and-one-file). Lines are
counted by `separator`. There are also `separator`, `buffer_size`, `encoding`,
`truncate_on_open` (but not `flush_interval`).

```python
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.handlers import RotatingFileHandler

handler = RotatingFileHandler("logs/app.log", max_lines=2, backup_count=2)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)

for number in range(7):
    log.info(f"line {number}")
handler.close()

print(sorted(path.name for path in Path("logs").iterdir()))
```

Output:

```text
['app.1.log.gz', 'app.2.log.gz', 'app.log']
```

`app.1…` is the newest archive. The limit is checked before writing, so the file
may slightly exceed `max_bytes`.

`max_bytes`, `max_lines` and `backup_count` are integers of at least 1, otherwise
`InvalidRotationLimitError`. A multi-line record (for example with a traceback)
counts as several lines.

## TimedRotatingFileHandler

Starts a new file by time. Parameters: `when`, `interval=1`, `backup_count=1`,
`compress=True`, `multiprocess=False`.

| `when` | Period |
| ----------------- | --------------------------------------------- |
| `"S"` | seconds |
| `"M"` | minutes |
| `"H"` (default) | hours |
| `"D"` | days |
| `"W"` | weeks |
| `"MIDNIGHT"` | at midnight UTC (`interval` has no effect) |

```python
import time
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.handlers import TimedRotatingFileHandler

handler = TimedRotatingFileHandler(
    "logs/timed.log", when="S", interval=1, backup_count=3, compress=False
)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)

log.info("before the pause")
time.sleep(1.2)
log.info("after the pause")
handler.close()

print(sorted(path.name for path in Path("logs").iterdir()))
```

Output:

```text
['timed.1.log', 'timed.log']
```

For a new or empty file the countdown starts when the handler is created. For a
non-empty one it runs from its modification time to the nearest period boundary,
so rotation survives a restart (for `W` the boundary falls on Thursday, 00:00
UTC). Rotation happens on the next write. Archive names contain no date.
`backup_count` must be at least 1.

## Multiple processes and one file

`RotatingFileHandler` and `TimedRotatingFileHandler` accept `multiprocess=True`.
Writing and rotation then happen under an inter-process lock.

```python
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.handlers import RotatingFileHandler

log = get_logger("worker")
log.handlers.clear()
log.handlers.add(
    RotatingFileHandler("shared.log", max_bytes=1_000_000, multiprocess=True)
)
log.info("shared file")
log.shutdown()

print(sorted(p.name for p in Path().glob("shared.log*")))
```

Output:

```text
['shared.log', 'shared.log.lock']
```

* Enable the mode in every process that writes to the file, and set the same
  rotation parameters.
* A service `.lock` file appears next to the log.
* The file is opened and closed for every record, so the mode is slower than
  usual: enable it only when there are several processes.

## RoutedHandler

Sends a record to the first matching handler.
`RoutedHandler(routes, default=None, ...)`, where `routes` is a list of
`(condition, handler)` pairs.

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.handlers import CallbackHandler, RoutedHandler

router = RoutedHandler(
    [
        (
            lambda r: r.level.value >= Level.ERROR.value,
            CallbackHandler(lambda r: print("to errors:", r.message)),
        ),
        (
            lambda r: "db" in r.tags,
            CallbackHandler(lambda r: print("to database:", r.message)),
        ),
    ],
    default=CallbackHandler(lambda r: print("other:", r.message)),
)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(router)

log.error("failure", tags=["db"])
log.info("query", tags=["db"])
log.info("misc")
router.close()      # closes all nested ones
```

Output:

```text
to errors: failure
to database: query
other: misc
```

`routes` can be any iterable of pairs, including a generator: routes are saved on
creation.

## CallbackHandler

Calls your function and passes it the [`Record`](record.md) itself.
`CallbackHandler(callback, on_close=None, ...)`

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import CallbackHandler

messages = []
handler = CallbackHandler(
    lambda r: messages.append(r.message), on_close=lambda: print("closed")
)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)

log.info("into the list")
print(messages)
handler.close()
```

Output:

```text
['into the list']
closed
```

A repeated `close()` does nothing; `on_close` is called once.

## NullHandler

Does nothing. Useful to “mute” output, for example in tests.

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import NullHandler

log = get_logger("app")
log.handlers.clear()
log.handlers.add(NullHandler())
log.info("nowhere")
print("metrics are still counted:", log.metrics.total())
```

Output:

```text
metrics are still counted: 1
```

Write your own handler from the [template](templates/interfaces/handlers.md).
There are no asynchronous handlers.
