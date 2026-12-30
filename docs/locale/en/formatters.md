# Formatters

A **formatter** turns a record into a string, that is, it is responsible for the
*appearance*. It is set on a handler (`formatter=...`) or on a logger
(`log.formatter.set(...)`), in which case handlers without their own use it.

| Class | What you get |
| ------------------- | ------------------------------------------------ |
| `SimpleFormatter` | a line built from your template |
| `PlainFormatter` | only the message text |
| `JSONFormatter` | JSON |
| `YAMLFormatter` | YAML |
| `HTMLFormatter` | HTML |
| `RegexFormatter` | the text after a regular expression replacement |
| `CallbackFormatter` | whatever your function returns |

A formatter can also be called directly: `formatter.format(record)` — a handy
way to try it out.

## SimpleFormatter

`SimpleFormatter(template, date_format=None, time_format=None, colored=False, show_traceback=True)`.
The default template:

```text
[${date} ${time}] ${logger_name} | ${level_name}: ${message}
```

| Variable | Value |
| --------------------------------------------------------------- | ------------------ |
| `${message}` | text |
| `${level}`, `${level_name}`, `${level_value}`, `${level_emoji}` | level |
| `${logger}`, `${logger_name}`, `${logger_id}` | logger |
| `${date}`, `${time}`, `${datetime}` | date and time (UTC) |
| `${context}`, `${tags}`, `${flags}` | record data |
| `${file}`, `${function}`, `${line}` | call site |
| `${sequence_id}` | record number |

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log = get_logger("app")
log.handlers.clear()
log.handlers.add(
    StreamHandler(
        formatter=SimpleFormatter(
            "${date} ${level_emoji} ${logger_name}: ${message} ${unknown}",
            date_format="%d.%m.%Y",
            colored=True,
        )
    )
)
log.info("hello")
```

Output:

```text
… ℹ️ app: hello ${unknown}
```

An unknown variable stays in the line as is. `time_format` is set the same way as
`date_format`, for example `"%H:%M:%S"`.

## PlainFormatter

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import PlainFormatter

record = get_logger("app").info("hello")
print(PlainFormatter().format(record))
```

Output:

```text
[date time] app | INFO: hello
hello
```

`PlainFormatter` and `RegexFormatter` also accept `show_traceback`. With
`RegexFormatter` the replacement applies to the traceback too.

## JSONFormatter, YAMLFormatter, HTMLFormatter

These three output **record fields** and accept the same parameters:

| Parameter | Meaning |
| ----------- | ------------------------------ |
| `include` | keep only these fields |
| `exclude` | remove these fields |
| `rename` | rename: `{"message": "msg"}` |
| `sort_keys` | sort by name |

`include` and `exclude` use the original names of
[record fields](record.md).

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import JSONFormatter

record = get_logger("app").info("hello", context={"id": 1}, tags=["a"])

formatter = JSONFormatter(
    include=["message", "tags", "context"],
    rename={"message": "msg"},
    sort_keys=True,
)
print(formatter.format(record))
print(len(JSONFormatter(exclude=["frame"]).format(record)) > 100)
```

Output:

```text
…
…"msg"…
True
```

YAML requires the `PyYAML` package. If it is built with `libyaml`, the fast
`CSafeDumper` is used, otherwise `SafeDumper`:

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import YAMLFormatter

record = get_logger("app").info("hello", tags=["a"])
print(YAMLFormatter(include=["message", "tags"]).format(record), end="")
```

Output:

```text
[date time] app | INFO: hello
message: hello
tags:
- a
```

`HTMLFormatter(template="table")` builds a table, `"pre"` a `<pre>` block with
JSON.

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import HTMLFormatter

record = get_logger("app").info("<b>")
print(HTMLFormatter(include=["message"]).format(record))
print(HTMLFormatter("pre").format(record)[:5])
```

Output:

```text
[date time] app | INFO: <b>
<table><tr><th>message</th><td>&lt;b&gt;</td></tr></table>
<pre>
```

What you need to know:

* `context` and `flags` are output as objects; values of unknown types as
  strings, and an object's reference to itself as `<recursion>`;
* `exception_info` is `null` or an object with the keys `type`, `message`,
  `traceback`;
* `level` looks like `ℹ️INFO[50]`;
* `HTMLFormatter("pre")` ignores `include`, `exclude`, `rename`, `sort_keys`.

## If you need JSON with real objects

```python
import json

from turboprint_logger import get_logger
from turboprint_logger.formatters import CallbackFormatter
from turboprint_logger.handlers import StreamHandler


def as_json(record):
    data = {"message": record.message, "context": dict(record.context)}
    return json.dumps(data, ensure_ascii=False, default=str)


log = get_logger("app")
log.handlers.clear()
log.handlers.add(StreamHandler(formatter=CallbackFormatter(as_json)))
log.info("hello", context={"id": 1})
```

Output:

```text
{"message": "hello", "context": {"id": 1}}
```

## RegexFormatter

`RegexFormatter(pattern, replacement="", flags=0)` takes only the message and
replaces what is found. `flags` are the flags of the `re` module.

```python
import re

from turboprint_logger import get_logger
from turboprint_logger.formatters import RegexFormatter

record = get_logger("app").info("Card 1234567812345678")
print(RegexFormatter(r"\d{16}", "[hidden]").format(record))
print(RegexFormatter(r"card", "Account", re.IGNORECASE).format(record))
```

Output:

```text
[date time] app | INFO: Card 1234567812345678
Card [hidden]
Account 1234567812345678
```

## CallbackFormatter

`CallbackFormatter(fn, on_error=None)` — your function receives a record and
returns a string. `on_error(record, exc)` is called if the function fails; if it
is absent or fails itself, the error message is also printed to `stderr`.

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import CallbackFormatter

record = get_logger("app").info("hello")

print(CallbackFormatter(lambda r: r.message.upper()).format(record))
safe = CallbackFormatter(lambda r: 1 / 0, on_error=lambda r, e: f"failure: {e}")
print(safe.format(record))
print(CallbackFormatter(lambda r: 1 / 0).format(record))
```

Output:

```text
[date time] app | INFO: hello
HELLO
failure: division by zero
<formatter_error: ZeroDivisionError: division by zero>
```

## Traceback

Ready-made formatters print the traceback themselves if the record has an
exception.

```python
from turboprint_logger import get_logger

log = get_logger("app")

try:
    1 / 0
except ZeroDivisionError:
    log.exception("calculation failed")
```

Output:

```text
[date time] app | ERROR: calculation failed
Traceback (most recent call last):
ZeroDivisionError: division by zero
```

The traceback text is built on the first formatting and stored in the record, so
notes added later with `add_note()` will not appear in the output.

To remove it: `SimpleFormatter(show_traceback=False)`, and for JSON, YAML and
HTML `exclude=["exception_info"]`.

Write your own formatter class from the
[template](templates/interfaces/formatters.md).
