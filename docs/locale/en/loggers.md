# Loggers

A **logger** is the object you write messages through. Usually each part of a
program gets its own: `shop.cart`, `shop.payment`. The name then shows where a
message came from, and each part can be configured separately.

## Get a logger

`get_logger(name="root", config=None, container=None)` returns the logger with
that name. If it does not exist yet, it is created.

```python
from turboprint_logger import Config, Level, Logger, get_logger

first = get_logger("app", Config(level=Level.DEBUG))
second = get_logger("app")               # the very same object
print(first is second)
print(Logger.get_logger("app") is first)  # the same through the class
print(get_logger())                       # no name: the root logger
```

Output:

```text
True
True
root
```

* `config` applies **only on creation**. Later use
  [`configure`](#change-settings-configure).
* You cannot write `Logger()`: it raises `LoggerInstantiationError`.

## Names

```python
from turboprint_logger import get_logger
from turboprint_logger.exceptions.validation import InvalidLoggerNameError

print(get_logger("  Shop.Cart  ").name)   # spaces stripped, lowercased

try:
    get_logger("1shop")
except InvalidLoggerNameError as exc:
    print("Not allowed:", exc)
```

Output:

```text
shop.cart
Not allowed: Invalid logger name: 1shop
```

Latin letters, digits and `_ . -` are allowed. Restrictions:

* a name cannot start with a digit, `.` or `-`;
* a name cannot end with `.` or `-`;
* `.` and `-` cannot follow each other in any combination (`..`, `--`, `.-`, `-.`).

These restrictions do not apply to `_`, so `get_logger(__name__)` also works in the file
you run, where `__name__` equals `__main__`.

The same restrictions apply to names of containers and levels, keys of `log.context` and
flags (a dot is not allowed in them at all).

## Parents and children

A dot in the name sets nesting: `shop.api` is a child of `shop`, which is a child
of `root`. Missing parents are created automatically.

```python
from turboprint_logger import Level, get_logger

parent = get_logger("shop")
parent.level.set(Level.ERROR)

child = get_logger("shop.api")
print(child.parent is parent)
print(child.level.get().name)

parent.level.set(Level.DEBUG)     # changed on the parent later
print(child.level.get().name)     # unchanged on the child
```

Output:

```text
True
ERROR
ERROR
```

A child without its own level copies the parent's explicitly set level **once, on
creation**. If the parent's level comes from `defaults`, the child takes the
current `defaults.level`. An empty list in `Config` (for example
`Config(handlers=[])`) means “no handlers”.

## What is passed along the chain

| What | Taken from parents? |
| ----------- | -------------------- |
| Processors | yes |
| Filters | yes |
| Handlers | **no**, only its own |

A new logger gets handlers from the defaults of its
[container](containers.md). To turn inheritance off: `propagate = False`.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import TagFilter

get_logger("shop").filters.add(~TagFilter(include=["noise"]))
child = get_logger("shop.api")

print(child.info("noise", tags=["noise"]) is None)   # dropped by the parent's filter
child.propagate = False                              # stop looking at parents
print(child.info("noise", tags=["noise"]) is None)
```

Output:

```text
True
[date time] shop.api | INFO: noise
False
```

## Logging methods

| Method | Level |
| --------------------- | ------------------------------------- |
| `debug(message)` | DEBUG |
| `info(message)` | INFO |
| `warning(message)` | WARNING |
| `error(message)` | ERROR |
| `fatal(message)` | FATAL |
| `exception(message)` | ERROR + details of the current error |
| `log(level, message)` | any |

Other levels, including `CRITICAL`, have no separate methods — use `log()`.

`level` in `log()` is `Level.INFO`, the name `"info"` (case-insensitive) or the
number `50`. An unknown name or number raises `InvalidLevelError`, another type
raises `InvalidLevelTypeError`, even if the logger is disabled.

All of them accept `tags`, `flags`, `context` by name; all except `exception`
also accept `exception_info`. They return a [record](record.md), or `None` if the
message did not get through.

```python
import sys

from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.DEBUG)

log.debug("debug")
log.info("info", tags=["a"], flags={"fast": True}, context={"id": 1})
log.warning("warning")
log.error("error")
log.fatal("fatal")
log.log(Level.AUDIT, "audit")
log.log("notice", "by name")
log.log(130, "by number")

try:
    int("abc")
except ValueError:
    first = log.exception("via exception()")
    second = log.error("the same by hand", exception_info=sys.exc_info())
    print(first.exception_info[0].__name__, second.exception_info[0].__name__)

print(log.log(Level.TRACE, "below the threshold"))
```

Output:

```text
[date time] app | DEBUG: debug
[date time] app | INFO: info
[date time] app | WARNING: warning
[date time] app | ERROR: error
[date time] app | FATAL: fatal
[date time] app | AUDIT: audit
[date time] app | ERROR: via exception()
[date time] app | ERROR: the same by hand
ValueError ValueError
None
```

## Properties

```python
from turboprint_logger import get_logger

log = get_logger("app.db")
print(log.name)
print(log.parent.name)
print(log.container.name)
print(type(log.logger_id).__name__)   # sequence number of the logger
print(log.propagate)
```

Output:

```text
app.db
app
default
int
True
```

Only `propagate` can be changed.

## Logger managers

Each setting is stored by its own **manager**, an attribute of the logger.

| Attribute | What it stores | More |
| -------------------------- | ------------------------ | -------------------------------- |
| `level` | importance threshold | [levels](levels.md#output-threshold) |
| `formatter` | default format | [formatters](formatters.md) |
| `handlers` | handlers | [handlers](handlers.md) |
| `filters` | filters | [filters](filters.md) |
| `processors` | processors | [processors](processors.md) |
| `context`, `tags`, `flags` | data of all records | [context](context.md) |
| `status` | switches | below |
| `metrics` | counters | below |

The lists (`handlers`, `filters`, `processors`) share these operations:

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import NullHandler

log = get_logger("app")
extra = NullHandler()

log.handlers.add(extra)
print(len(log.handlers), extra in log.handlers)
print(log.handlers.get()[-1] is extra)
print(log.handlers.remove(extra), log.handlers.remove(extra))

with log.handlers.temporary(NullHandler()):   # temporarily REPLACE all
    log.info("goes nowhere")
log.info("visible again")

log.handlers.clear()
print(len(log.handlers))
```

Output:

```text
2 True
True
True False
[date time] app | INFO: visible again
0
```

`temporary(..., replace=False)` adds for the duration of the block instead of
replacing.

The temporary value of any `temporary` is visible only to the current thread or
`asyncio` task; new threads do not see it. Changes made inside the block are
reverted on exit.

## Status: switches

| Switch | What it turns off |
| ----------------- | ----------------------------------------------- |
| `logger` | the whole logger |
| `handlers` | own handlers |
| `filters` | own filters (records are no longer checked) |
| `global_handlers` | the container's shared handlers |
| `global_filters` | the container's shared filters |

```python
from turboprint_logger import get_logger

log = get_logger("app")
switch = log.status.logger

switch.disable()
print(log.info("silence"))
switch.enable()
print(switch.toggle(), switch.toggle())   # toggle there and back
switch.set(True)
print(switch.enabled, switch.get(), bool(switch))

with switch.temporary(status=False):
    log.info("not visible inside the block")
log.info("visible outside")
```

Output:

```text
None
False True
True True True
[date time] app | INFO: visible outside
```

## Metrics: how many messages there were

Records that passed the level and the filters are counted.

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.info("one")
log.info("two")
log.error("three")

print({level.name: n for level, n in log.metrics.items().items()})
print(dict(log.metrics.get()))          # keys are level numbers
print(log.metrics.total())

log.metrics.add(Level.ERROR)            # change a counter by hand
log.metrics.subtract(Level.INFO)
print(dict(log.metrics.get()))

log.metrics.reset(Level.ERROR)
print(log.metrics.total())
log.metrics.reset()                     # reset everything
print(log.metrics.total())
```

Output:

```text
[date time] app | INFO: one
[date time] app | INFO: two
[date time] app | ERROR: three
{'INFO': 2, 'ERROR': 1}
{50: 2, 130: 1}
3
{50: 1, 130: 2}
1
0
```

## Change settings: `configure`

`Config` is a set of settings. All fields are optional; only the given ones are
changed.

| Field | Value |
| ----------------------------------- | -------------------------------- |
| `level` | level: object, name or number |
| `formatter` | formatter |
| `handlers`, `filters`, `processors` | lists, **replace** the old ones |
| `context` | dict, **extends** the old one |
| `tags`, `flags` | replace the old ones |
| `propagate` | whether to inherit from parents |
| `status` | whether the logger is enabled |

```python
from turboprint_logger import Config, get_logger
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log = get_logger("app")
log.configure(
    Config(
        level="debug",
        handlers=[StreamHandler(formatter=SimpleFormatter("${level_name} ${message}"))],
    )
)
log.debug("configured")
```

Output:

```text
DEBUG configured
```

`configure` closes the handlers that were replaced.

## Copy a logger: `clone`

```python
from turboprint_logger import get_logger

log = get_logger("app")
log.tags.add("v2")

copy = log.clone()                 # default name: app.clone
other = log.clone("worker")
print(copy.name, other.name, sorted(other.tags.get()))
```

Output:

```text
app.clone worker ['v2']
```

A copy uses **the same handler objects**. `shutdown()` of one of them does not
close a shared handler. If the name passed to `clone` is taken,
`LoggerAlreadyExistsError` is raised; the default name gets a number
(`app.clone2`).

## Clearing and shutting down

| Method | Action |
| ------------ | ------------------------------------------------------------------ |
| `clear()` | remove handlers, filters, processors, context, tags, flags |
| `flush()` | write out handler buffers |
| `shutdown()` | `flush`, close handlers, disable the logger, reset metrics |

```python
from turboprint_logger import get_logger

log = get_logger("app")
log.tags.add("x")
log.clear()
print(len(log.handlers), len(log.tags))

log.flush()
log.shutdown()
print(log.status.logger.enabled, log.info("after shutdown"))
```

Output:

```text
0 0
False None
```

## What happens to a message

1. The logger's status and level are checked.
2. A record is created with context, tags and flags.
3. The `start` of processors runs: shared ones, then own and parent ones.
4. Shared filters, then own and parent ones.
5. Metrics are increased.
6. Shared handlers, then own ones.
7. The `end` of processors runs in reverse order.

If a filter drops a record, steps 5–7 are skipped.
