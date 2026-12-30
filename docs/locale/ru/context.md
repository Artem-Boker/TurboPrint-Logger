# Контекст, теги, флаги и язык сообщений

Кроме текста, у записи есть дополнительные данные:

* **контекст** — пары «ключ — значение»: `user_id=7`;
* **теги** — метки: `"db"`, `"http"`;
* **флаги** — переключатели «да/нет»: `slow=True`.

Их задают **логгеру** (попадут во все записи) или **одному вызову**. Значения вызова
добавляются к значениям логгера и при совпадении ключей побеждают.

```python
from turboprint_logger import get_logger

log = get_logger("app")
log.context.update(service="api", zone="eu")
log.tags.add("backend")
log.flags.update(slow=False)

record = log.info("запрос", context={"zone": "us"}, tags=["http"], flags={"slow": True})
print(dict(record.context))
print(sorted(record.tags))
print(dict(record.flags))
```

Вывод:

```text
[дата время] app | INFO: запрос
{'service': 'api', 'zone': 'us'}
['backend', 'http']
{'slow': True}
```

## Контекст

```python
from turboprint_logger import get_logger

log = get_logger("app")
ctx = log.context

ctx.update(Service="api")          # ключи становятся строчными
ctx["region"] = "eu"
print(ctx["service"])
print(ctx.keys(), ctx.values())
print(ctx.items())
print(ctx.get())                   # копия словаря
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

Вывод:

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

Ключи `log.context` — латиница, цифры, `_`, `-` (не начинаются с цифры или `-`, не
заканчиваются на `-`, без `--`). Ключи `context` отдельного вызова не
проверяются.

## Объекты с методом `__log__`

Объект может сам сказать, какие данные о нём записать:

```python
from turboprint_logger import get_logger


class User:
    def __log__(self):
        return {"id": 7, "name": "Анна"}      # пароль сюда не кладём


record = get_logger("app").info("вход", context={"user": User()})
print(dict(record.context))
```

Вывод:

```text
[дата время] app | INFO: вход
{'user.id': 7, 'user.name': 'Анна'}
```

Работает только для `context` самого вызова. Если метод упал или вернул не словарь,
ключ пропускается, а в `stderr` появляется сообщение. Объекты `dataclass`
превращаются в словарь автоматически:

```python
from dataclasses import dataclass

from turboprint_logger import get_logger


@dataclass
class Point:
    x: int
    y: int


record = get_logger("app").info("точка", context={"p": Point(1, 2)})
print(record.context["p"])
```

Вывод:

```text
[дата время] app | INFO: точка
{'x': 1, 'y': 2}
```

## Теги

```python
from turboprint_logger import get_logger

log = get_logger("app")
log.tags.add("backend", "db")
print(sorted(log.tags.get()))
print("db" in log.tags, len(log.tags))
log.tags.remove("db")

with log.tags.temporary("migration"):                  # заменить
    print(sorted(log.tags.get()))
with log.tags.temporary("migration", replace=False):   # добавить
    print(sorted(log.tags.get()))

log.tags.clear()
print(log.tags.get())
```

Вывод:

```text
['backend', 'db']
True 2
['migration']
['backend', 'migration']
set()
```

Обратите внимание: `temporary` у **тегов** по умолчанию заменяет набор, а у
**контекста** и **флагов** — дополняет.

## Флаги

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

Вывод:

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

## Потоки и asyncio

`context` и `flags` хранятся в `contextvars`. Значения, заданные логгеру через
`update`, **не видны в новом потоке** — задавайте их внутри него. Задача asyncio
получает копию значений на момент своего создания. Теги общие для всех потоков.

`temporary` не блокирует другие потоки: временное значение (включая теги) видно только
текущему потоку или задаче. Изменения внутри блока при выходе из него пропадают.

```python
import threading

from turboprint_logger import get_logger

log = get_logger("app")
log.context.update(main="yes")


def worker():
    print("в потоке:", log.context.get())
    log.context.update(worker="1")


thread = threading.Thread(target=worker)
thread.start()
thread.join()
print("в главном:", log.context.get())
```

Вывод:

```text
в потоке: {}
в главном: {'main': 'yes'}
```

## LocaleManager: язык сообщений библиотеки

Переводятся только сообщения **самой библиотеки** (ошибки), а не ваши тексты.
Доступны `en` (по умолчанию) и `ru`.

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

Вывод:

```text
ru
Недопустимое значение (имя логгера): !!
Invalid logger name: !!
Недопустимое значение (имя логгера): !!
```

Язык хранится отдельно для каждого потока: в новом потоке снова `en`.

У каждой задачи `asyncio` язык тоже свой: она получает тот, что был установлен в
момент её создания, а изменения внутри задачи не видны снаружи:

```python
import asyncio

from turboprint_logger import LocaleManager


async def task():
    LocaleManager.set("ru")
    print("в задаче:", LocaleManager.get())


async def main():
    await asyncio.create_task(task())
    print("снаружи:", LocaleManager.get())


asyncio.run(main())
```

Вывод:

```text
в задаче: ru
снаружи: en
```

Регистр и регион не важны: `RU`, `ru_RU` и `en-US` принимаются. Другой язык вызывает
`UnsupportedLanguageError`, а текущий язык не меняется:

```python
from turboprint_logger import LocaleManager
from turboprint_logger.exceptions import UnsupportedLanguageError

try:
    LocaleManager.set("de")
except UnsupportedLanguageError as exc:
    print(exc)
```

Вывод:

```text
Locale not supported: 'de'
```
