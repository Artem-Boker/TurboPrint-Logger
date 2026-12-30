# Context, tags, flags and message language

Besides the text, a record has additional data:

* **context** — key–value pairs: `user_id=7`;
* **tags** — labels: `"db"`, `"http"`;
* **flags** — yes/no switches: `slow=True`.

You set them on a **logger** (they go into every record) or on a **single call**.
The call's values are added to the logger's values and win when keys match.

```python
from turboprint_logger import get_logger

log = get_logger("app")
log.context.update(service="api", zone="eu")
log.tags.add("backend")
log.flags.update(slow=False)

record = log.info("request", context={"zone": "us"}, tags=["http"], flags={"slow": True})
print(dict(record.context))
print(sorted(record.tags))
print(dict(record.flags))
```

Output:

```text
[date time] app | INFO: request
{'service': 'api', 'zone': 'us'}
['backend', 'http']
{'slow': True}
```

## Context

```python
from turboprint_logger import get_logger

log = get_logger("app")
ctx = log.context

ctx.update(Service="api")          # keys become lowercase
ctx["region"] = "eu"
print(ctx["service"])
print(ctx.keys(), ctx.values())
print(ctx.items())
print(ctx.get())                   # a copy of the dict
for key, value in ctx:
    print(key, "=", value)

del ctx["region"]
with ctx.temporary(request_id="r-1"):
    print(ctx.get())
with ctx.temporary(replace=True, only="this"):
    print(ctx.get())
print(ctx.get())

ctx.clear()
print(ctx.get())
```

Output:

```text
api
['service', 'region'] ['api', 'eu']
[('service', 'api'), ('region', 'eu')]
{'service': 'api', 'region': 'eu'}
service = api
region = eu
{'service': 'api', 'request_id': 'r-1'}
{'only': 'this'}
{'service': 'api'}
{}
```

Keys of `log.context` are Latin letters, digits, `_`, `-` (they cannot start with a digit
or `-`, end with `-` or contain `--`). Keys of a single
call's `context` are not validated.

## Objects with a `__log__` method

An object can say itself what data about it should be logged:

```python
from turboprint_logger import get_logger


class User:
    def __log__(self):
        return {"id": 7, "name": "Anna"}      # do not put the password here


record = get_logger("app").info("login", context={"user": User()})
print(dict(record.context))
```

Output:

```text
[date time] app | INFO: login
{'user.id': 7, 'user.name': 'Anna'}
```

This works only for the `context` of the call itself. If the method fails or
returns something other than a dict, the key is skipped and a message appears in
`stderr`. `dataclass` objects are turned into a dict automatically:

```python
from dataclasses import dataclass

from turboprint_logger import get_logger


@dataclass
class Point:
    x: int
    y: int


record = get_logger("app").info("point", context={"p": Point(1, 2)})
print(record.context["p"])
```

Output:

```text
[date time] app | INFO: point
{'x': 1, 'y': 2}
```

## Tags

```python
from turboprint_logger import get_logger

log = get_logger("app")
log.tags.add("backend", "db")
print(sorted(log.tags.get()))
print("db" in log.tags, len(log.tags))
log.tags.remove("db")

with log.tags.temporary("migration"):                  # replace
    print(sorted(log.tags.get()))
with log.tags.temporary("migration", replace=False):   # add
    print(sorted(log.tags.get()))

log.tags.clear()
print(log.tags.get())
```

Output:

```text
['backend', 'db']
True 2
['migration']
['backend', 'migration']
set()
```

Note: `temporary` of **tags** replaces the set by default, while that of
**context** and **flags** extends it.

## Flags

```python
from turboprint_logger import get_logger

log = get_logger("app")
flags = log.flags

flags.update(verbose=True)
flags["debug_sql"] = False
print(flags["verbose"], "verbose" in flags)
print(flags.keys(), flags.values())
print(flags.items())
print(flags.get())
print(flags.is_enabled("verbose"), flags.is_enabled("missing"))
print(flags.is_enabled("missing", default=True))

del flags["debug_sql"]
with flags.temporary(trace=True):
    print(flags.get())
with flags.temporary(replace=True, only=True):
    print(flags.get())
for name, value in flags:
    print(name, value)
flags.clear()
print(flags.get())
```

Output:

```text
True True
['verbose', 'debug_sql'] [True, False]
[('verbose', True), ('debug_sql', False)]
{'verbose': True, 'debug_sql': False}
True False
True
{'verbose': True, 'trace': True}
{'only': True}
verbose True
{}
```

## Threads and asyncio

`context` and `flags` are stored in `contextvars`. Values set on a logger with
`update` are **not visible in a new thread** — set them inside it. An asyncio
task gets a copy of the values as of its creation. Tags are shared by all
threads.

`temporary` does not block other threads: the temporary value (including tags) is
visible only to the current thread or task. Changes inside the block are lost on
exit.

```python
import threading

from turboprint_logger import get_logger

log = get_logger("app")
log.context.update(main="yes")


def worker():
    print("in the thread:", log.context.get())
    log.context.update(worker="1")


thread = threading.Thread(target=worker)
thread.start()
thread.join()
print("in the main one:", log.context.get())
```

Output:

```text
in the thread: {}
in the main one: {'main': 'yes'}
```

## LocaleManager: language of library messages

Only the messages of **the library itself** (errors) are translated, not your
texts. `en` (default) and `ru` are available.

```python
from turboprint_logger import LocaleManager, get_logger
from turboprint_logger.exceptions.validation import InvalidLoggerNameError


def show():
    try:
        get_logger("!!")
    except InvalidLoggerNameError as exc:
        print(exc)


LocaleManager.set("ru")
print(LocaleManager.get())
show()
with LocaleManager.temporary("en"):
    show()
show()
```

Output:

```text
ru
Недопустимое значение (имя логгера): !!
Invalid logger name: !!
Недопустимое значение (имя логгера): !!
```

The language is stored separately for each thread: a new thread has `en` again.

Each `asyncio` task also has its own language: it gets the one set at the moment
of its creation, and changes inside the task are not visible outside:

```python
import asyncio

from turboprint_logger import LocaleManager


async def task():
    LocaleManager.set("ru")
    print("in the task:", LocaleManager.get())


async def main():
    await asyncio.create_task(task())
    print("outside:", LocaleManager.get())


asyncio.run(main())
```

Output:

```text
in the task: ru
outside: en
```

Case and region do not matter: `RU`, `ru_RU` and `en-US` are accepted. Another
language raises `UnsupportedLanguageError`, and the current language does not
change:

```python
from turboprint_logger import LocaleManager
from turboprint_logger.exceptions import UnsupportedLanguageError

try:
    LocaleManager.set("de")
except UnsupportedLanguageError as exc:
    print(exc)
```

Output:

```text
Locale not supported: 'de'
```
