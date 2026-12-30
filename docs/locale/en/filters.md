# Filters

A **filter** decides whether to let a record through: its `filter(record)` method
returns `True` (let through) or `False` (drop). If there are several filters, all
must agree.

| Where to add                | What it affects              |
| --------------------------- | ---------------------------- |
| `log.filters.add(...)`      | the logger and its children  |
| `Handler(filters=[...])`    | only this handler            |
| `container.globals.filters` | all loggers of the container |

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.filters import LevelFilter

log = get_logger("app")
log.filters.add(LevelFilter(min_level=Level.ERROR))

log.info("dropped")
log.error("passed")
log.filters.clear()
log.info("no more filters")
```

Output:

```text
[date time] app | ERROR: passed
[date time] app | INFO: no more filters
```

In the examples below `log.info(...)` returns the record if it got through and
`None` if not, so the result is visible right away.

## LevelFilter

`LevelFilter(min_level=None, max_level=None, allowed_levels=None)`

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.filters import LevelFilter

record = get_logger("app").info("x")
print(LevelFilter(min_level=Level.ERROR).filter(record))
print(LevelFilter(max_level=Level.ERROR).filter(record))
print(LevelFilter(allowed_levels=[Level.INFO, Level.AUDIT]).filter(record))
```

Output:

```text
[date time] app | INFO: x
False
True
True
```

## NameFilter

`NameFilter(pattern, mode, ignorecase=True)` — by logger name. `mode` is
required: `exact`, `startswith`, `endswith`, `contains`, `regex`.

Logger names are always lowercase. With `ignorecase=True` the pattern's case does
not matter; with `ignorecase=False` a pattern with capital letters will not match
in the text modes. An invalid `regex` pattern raises `re.error` when the filter
is created.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import NameFilter

record = get_logger("shop.api").info("x")
for pattern, mode in [
    ("shop.api", "exact"),
    ("shop", "startswith"),
    ("api", "endswith"),
    ("p.a", "contains"),
    (r"^shop\.\w+$", "regex"),
]:
    print(mode, NameFilter(pattern, mode).filter(record))
```

Output:

```text
[date time] shop.api | INFO: x
exact True
startswith True
endswith True
contains True
regex True
```

## TagFilter

`TagFilter(include=None, exclude=None)` — requires **all** tags from `include`
and none from `exclude`.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import TagFilter

record = get_logger("app").info("x", tags=["db", "slow"])
print(TagFilter(include=["db"]).filter(record))
print(TagFilter(include=["db", "http"]).filter(record))
print(TagFilter(exclude=["slow"]).filter(record))
```

Output:

```text
[date time] app | INFO: x
True
False
False
```

## FlagFilter

`FlagFilter(enabled=None, disabled=None, match_all=True)`

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import FlagFilter

record = get_logger("app").info("x", flags={"a": True, "b": False})
print(FlagFilter(enabled=["a"], disabled=["b"]).filter(record))
print(FlagFilter(enabled=["a", "b"]).filter(record))
print(FlagFilter(enabled=["a", "b"], match_all=False).filter(record))
```

Output:

```text
[date time] app | INFO: x
True
False
True
```

## ContextFilter

`ContextFilter(match_all=True, **conditions)`. A condition is a value, a function
or a compiled regular expression. A missing key gives `None`; an error in the
function means “did not match”.

```python
import re

from turboprint_logger import get_logger
from turboprint_logger.filters import ContextFilter

record = get_logger("app").info("x", context={"status": 503, "path": "/api/pay"})
print(ContextFilter(status=503).filter(record))
print(ContextFilter(status=lambda s: s >= 500).filter(record))
print(ContextFilter(path=re.compile("^/api")).filter(record))
print(ContextFilter(status=200, path="/api/pay").filter(record))
print(ContextFilter(match_all=False, status=200, path="/api/pay").filter(record))
```

Output:

```text
[date time] app | INFO: x
True
True
True
False
True
```

## AttributeFilter

`AttributeFilter(value, key="message", mode="full")`; `mode`: `full`,
`startswith`, `endswith`, `in`.

The `key` parameter (here and in the following filters) is `message`, `logger`,
`level`, `file`, `function` or a context key.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import AttributeFilter

record = get_logger("app").info("payment failed", context={"user": "anna"})
print(AttributeFilter("payment failed").filter(record))
print(AttributeFilter("payment", mode="startswith").filter(record))
print(AttributeFilter("failed", mode="endswith").filter(record))
print(AttributeFilter("nn", key="user", mode="in").filter(record))
```

Output:

```text
[date time] app | INFO: payment failed
True
True
True
True
```

## RegexFilter

`RegexFilter(pattern, key="message", ignorecase=True)`. A string pattern must
match the **whole** value (it is wrapped in `^…$`). To search for part of a
string, pass `re.compile(...)`.

```python
import re

from turboprint_logger import get_logger
from turboprint_logger.filters import RegexFilter

record = get_logger("app").info("Error 42")
print(RegexFilter("error").filter(record))
print(RegexFilter(r"error \d+").filter(record))
print(RegexFilter(re.compile(r"\d+")).filter(record))
```

Output:

```text
[date time] app | INFO: Error 42
False
True
True
```

## ExceptionFilter

`ExceptionFilter(exception_types=None, include=True)` — by exception type.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import ExceptionFilter

log = get_logger("app")
try:
    {}["no"]
except KeyError:
    record = log.exception("x")

print(ExceptionFilter([LookupError]).filter(record))              # and subclasses
print(ExceptionFilter([LookupError], include=False).filter(record))
```

Output:

```text
[date time] app | ERROR: x
True
False
```

Without a list of types, `include=True` drops everything and `include=False`
lets everything through.

## TimeFilter

`TimeFilter(start=None, end=None)` — lets records through during the given hours
(`datetime.time`, in your local time). The interval may cross midnight.

```python
from datetime import time

from turboprint_logger import get_logger
from turboprint_logger.filters import TimeFilter

log = get_logger("app")
log.filters.add(TimeFilter(start=time(0, 0), end=time(23, 59, 59, 999999)))
log.info("all day")
```

Output:

```text
[date time] app | INFO: all day
```

## SamplingFilter

`SamplingFilter(rate)` — lets through a random share of records: `0` none, `1`
all, `0.1` about every tenth.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import SamplingFilter

record = get_logger("app").info("x")
print(SamplingFilter(1).filter(record), SamplingFilter(0).filter(record))
```

Output:

```text
[date time] app | INFO: x
True False
```

## RateLimitFilter

`RateLimitFilter(rate, per=1.0, burst=None, key=None)` — no more than `rate`
records per `per` seconds. `burst` is how many can be released at once, `key`
counts separately for each value of a field.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import RateLimitFilter

log = get_logger("app")
log.filters.add(RateLimitFilter(rate=2, per=60, key="message"))

for _ in range(4):
    log.info("repeat")
log.info("other")
```

Output:

```text
[date time] app | INFO: repeat
[date time] app | INFO: repeat
[date time] app | INFO: other
```

The capacity equals `burst` or `rate`; if it is less than 1, everything is
dropped. Instead of `rate=0.5` write `rate=1, per=2`.

## CooldownFilter

`CooldownFilter(cooldown, key=None)` — pauses after a record has been let
through. `key` is a field name or a function of the record. Records without the
field named by a string in `key` share one common pause.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import CooldownFilter

log = get_logger("app")
log.filters.add(CooldownFilter(60, key=lambda r: r.message))

log.info("disk is full")
log.info("disk is full")   # still pausing
log.info("no network")     # a different key
```

Output:

```text
[date time] app | INFO: disk is full
[date time] app | INFO: no network
```

## DeduplicationFilter

`DeduplicationFilter(maxsize=1000, seconds=1.0)` — removes identical messages
(same logger, level and text) within `seconds`. Requires `cachetools`.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import DeduplicationFilter

log = get_logger("app")
log.filters.add(DeduplicationFilter(seconds=5))
log.info("same thing")
log.info("same thing")
```

Output:

```text
[date time] app | INFO: same thing
```

## Combining filters: `&`, `|`, `~`

| Expression | The record passes if        |
| ---------- | --------------------------- |
| `a & b`    | both filters let it through |
| `a \| b`   | at least one does           |
| `~a`       | filter `a` does not         |

Precedence is the same as in Python: `~` first, then `&`, then `|`. Use
parentheses to set the order.

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.filters import LevelFilter, TagFilter

errors = LevelFilter(min_level=Level.ERROR)
db = TagFilter(include=["db"])
health = TagFilter(include=["health"])

log = get_logger("app")
log.filters.add((errors | db) & ~health)

log.info("ordinary")
log.info("query", tags=["db"])
log.error("failure")
log.error("check", tags=["health"])
```

Output:

```text
[date time] app | INFO: query
[date time] app | ERROR: failure
```

Evaluation goes left to right and stops as soon as the answer is known: in `a & b`
filter `b` is not called if `a` dropped the record, and in `a | b` if `a` let it
through. This matters for stateful filters (`RateLimitFilter`, `CooldownFilter`,
`DeduplicationFilter`): put them to the right of simple conditions in `&`, so that
dropped records do not use up the limit.

Write `&` and `|`, not `and` and `or`: the expression `a and b` silently returns
only `b`.

## CallbackFilter

`CallbackFilter(fn, on_error="raise")` — your own condition. `on_error`:
`"pass"` lets the record through on failure, `"drop"` drops it, `"raise"` passes
the error on. With `"pass"` and `"drop"` the error details are also printed to
`stderr`.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import CallbackFilter

record = get_logger("app").info("hello")
print(CallbackFilter(lambda r: len(r.message) > 3).filter(record))
print(CallbackFilter(lambda r: 1 / 0, on_error="pass").filter(record))
print(CallbackFilter(lambda r: 1 / 0, on_error="drop").filter(record))
```

Output:

```text
[date time] app | INFO: hello
True
True
False
```

## If a filter fails

An exception inside a filter is printed to `stderr`, and the record is
**dropped**: entirely for a logger filter or a shared filter, and only for that
handler for a handler filter.

Write your own filter from the [template](templates/interfaces/filters.md).
