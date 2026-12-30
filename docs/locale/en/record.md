# Record: a log entry

A `Record` is one message with all its details. Filters, processors, formatters
and handlers receive it, and logger methods return it.

## Fields

| Field | What is inside | Can be changed in a processor |
| -------------------------------------- | -------------------------------- | :---------------------------: |
| `message` | text | yes |
| `level` | level `LevelType` | yes |
| `context` | dict of data | yes |
| `tags` | set of tags | yes |
| `flags` | dict of flags | yes |
| `exception_info` | a triple like `sys.exc_info()` | yes |
| `logger` | logger | no |
| `sequence_id` | sequence number of the record | no |
| `logger_id` | logger number | no |
| `file`, `function`, `line` | call site | no |
| `frame` | stack frame | no |
| `date_time` | time in UTC | no |
| `host_name`, `process_id`, `thread_id` | computer, process, thread | no |

```python
from turboprint_logger import get_logger


def pay():
    return get_logger("shop").info("payment", flags={"test": True, "slow": False})


record = pay()
print(record.message, record.level.name, record.logger.name)
print(record.function, record.line > 0, record.file.endswith(".py"))
print(record.date_time.tzname())
print(record.enabled_flags, record.disabled_flags)
print(record.record_mode)
```

Output:

```text
[date time] shop | INFO: payment
payment INFO shop
pay True True
UTC
{'test'} {'slow'}
readonly
```

## Methods

* `copy()` — an independent copy of the record; a copy of a `readonly` record is
  also read-only;
* `to_dict()` — all fields as a dict.

```python
from turboprint_logger import get_logger

record = get_logger("app").info("hello")
clone = record.copy()
print(clone is record, clone.message)
print(record.to_dict()["message"])
```

Output:

```text
[date time] app | INFO: hello
False hello
hello
```

The traceback built by a formatter is remembered in the record, and the next
formatters take the ready text. This is internal data: it is not in `to_dict()`.
A copy of the record builds the traceback anew.

## It can only be changed in a processor

After processors the record is read-only.

```python
from turboprint_logger import get_logger
from turboprint_logger.exceptions.core import RecordMutationError

record = get_logger("app").info("hello")
try:
    record.message = "other"
except RecordMutationError as exc:
    print(exc)
```

Output:

```text
[date time] app | INFO: hello
Cannot set 'message': record is read-only
```

The `frame` field keeps the function's local variables alive, so do not hoard
records for long — keep only the values you need.

## `Record` in your own functions

The `Record` class is handy as a type hint — the code editor will suggest the
fields:

```python
from turboprint_logger import Record, get_logger
from turboprint_logger.handlers import CallbackHandler


def show(record: Record) -> None:
    print(f"{record.level.name}: {record.message}")


log = get_logger("app")
log.handlers.clear()
log.handlers.add(CallbackHandler(show))
log.info("hello")
```

Output:

```text
INFO: hello
```
