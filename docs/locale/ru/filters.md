# Фильтры

**Фильтр** решает, пропустить запись или нет: его метод `filter(record)` возвращает
`True` (пропустить) или `False` (отбросить). Если фильтров несколько, должны
согласиться все.

| Куда добавить               | На что действует       |
| --------------------------- | ---------------------- |
| `log.filters.add(...)`      | логгер и его дети      |
| `Handler(filters=[...])`    | только этот обработчик |
| `container.globals.filters` | все логгеры контейнера |

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.filters import LevelFilter

log = get_logger("app")
log.filters.add(LevelFilter(min_level=Level.ERROR))

log.info("отброшено")
log.error("прошло")
log.filters.clear()
log.info("фильтров больше нет")
```

Вывод:

```text
[дата время] app | ERROR: прошло
[дата время] app | INFO: фильтров больше нет
```

В примерах ниже функция `log.info(...)` возвращает запись, если та прошла, и `None`,
если нет — так результат видно сразу.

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

Вывод:

```text
[дата время] app | INFO: x
False
True
True
```

## NameFilter

`NameFilter(pattern, mode, ignorecase=True)` — по имени логгера. `mode` обязателен:
`exact`, `startswith`, `endswith`, `contains`, `regex`.

Имена логгеров всегда в нижнем регистре. При `ignorecase=True` регистр шаблона не
важен, при `ignorecase=False` шаблон с заглавными буквами в текстовых режимах не
совпадёт. Неверный `regex`-шаблон вызывает `re.error` при создании фильтра.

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

Вывод:

```text
[дата время] shop.api | INFO: x
exact True
startswith True
endswith True
contains True
regex True
```

## TagFilter

`TagFilter(include=None, exclude=None)` — нужны **все** теги из `include` и ни одного
из `exclude`.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import TagFilter

record = get_logger("app").info("x", tags=["db", "slow"])
print(TagFilter(include=["db"]).filter(record))
print(TagFilter(include=["db", "http"]).filter(record))
print(TagFilter(exclude=["slow"]).filter(record))
```

Вывод:

```text
[дата время] app | INFO: x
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

Вывод:

```text
[дата время] app | INFO: x
True
False
True
```

## ContextFilter

`ContextFilter(match_all=True, **условия)`. Условие — значение, функция или
скомпилированное регулярное выражение. Отсутствующий ключ даёт `None`; ошибка в
функции означает «не подошло».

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

Вывод:

```text
[дата время] app | INFO: x
True
True
True
False
True
```

## AttributeFilter

`AttributeFilter(value, key="message", mode="full")`; `mode`: `full`, `startswith`,
`endswith`, `in`.

Параметр `key` (здесь и в следующих фильтрах) — это `message`, `logger`, `level`,
`file`, `function` или ключ контекста.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import AttributeFilter

record = get_logger("app").info("payment failed", context={"user": "anna"})
print(AttributeFilter("payment failed").filter(record))
print(AttributeFilter("payment", mode="startswith").filter(record))
print(AttributeFilter("failed", mode="endswith").filter(record))
print(AttributeFilter("nn", key="user", mode="in").filter(record))
```

Вывод:

```text
[дата время] app | INFO: payment failed
True
True
True
True
```

## RegexFilter

`RegexFilter(pattern, key="message", ignorecase=True)`. Строковый шаблон должен
совпасть со **всем** значением (он оборачивается в `^…$`). Для поиска части строки
передайте `re.compile(...)`.

```python
import re

from turboprint_logger import get_logger
from turboprint_logger.filters import RegexFilter

record = get_logger("app").info("Error 42")
print(RegexFilter("error").filter(record))
print(RegexFilter(r"error \d+").filter(record))
print(RegexFilter(re.compile(r"\d+")).filter(record))
```

Вывод:

```text
[дата время] app | INFO: Error 42
False
True
True
```

## ExceptionFilter

`ExceptionFilter(exception_types=None, include=True)` — по типу исключения.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import ExceptionFilter

log = get_logger("app")
try:
    {}["нет"]
except KeyError:
    record = log.exception("x")

print(ExceptionFilter([LookupError]).filter(record))              # и наследники
print(ExceptionFilter([LookupError], include=False).filter(record))
```

Вывод:

```text
[дата время] app | ERROR: x
True
False
```

Без списка типов `include=True` отбрасывает всё, а `include=False` пропускает всё.

## TimeFilter

`TimeFilter(start=None, end=None)` — пропускает записи в заданные часы
(`datetime.time`, по вашему местному времени). Интервал может идти через полночь.

```python
from datetime import time

from turboprint_logger import get_logger
from turboprint_logger.filters import TimeFilter

log = get_logger("app")
log.filters.add(TimeFilter(start=time(0, 0), end=time(23, 59, 59, 999999)))
log.info("весь день")
```

Вывод:

```text
[дата время] app | INFO: весь день
```

## SamplingFilter

`SamplingFilter(rate)` — пропускает случайную долю записей: `0` — ничего, `1` — всё,
`0.1` — примерно каждую десятую.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import SamplingFilter

record = get_logger("app").info("x")
print(SamplingFilter(1).filter(record), SamplingFilter(0).filter(record))
```

Вывод:

```text
[дата время] app | INFO: x
True False
```

## RateLimitFilter

`RateLimitFilter(rate, per=1.0, burst=None, key=None)` — не больше `rate` записей за
`per` секунд. `burst` — сколько можно выпустить разом, `key` — считать отдельно для
каждого значения поля.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import RateLimitFilter

log = get_logger("app")
log.filters.add(RateLimitFilter(rate=2, per=60, key="message"))

for _ in range(4):
    log.info("повтор")
log.info("другое")
```

Вывод:

```text
[дата время] app | INFO: повтор
[дата время] app | INFO: повтор
[дата время] app | INFO: другое
```

Ёмкость равна `burst` или `rate`; если она меньше 1, отбрасывается всё. Вместо
`rate=0.5` пишите `rate=1, per=2`.

## CooldownFilter

Записи без поля, заданного строкой в `key`, делят одну общую паузу.

`CooldownFilter(cooldown, key=None)` — после пропущенной записи делает паузу.
`key` — имя поля или функция от записи.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import CooldownFilter

log = get_logger("app")
log.filters.add(CooldownFilter(60, key=lambda r: r.message))

log.info("диск заполнен")
log.info("диск заполнен")   # ещё идёт пауза
log.info("нет сети")        # другой ключ
```

Вывод:

```text
[дата время] app | INFO: диск заполнен
[дата время] app | INFO: нет сети
```

## DeduplicationFilter

`DeduplicationFilter(maxsize=1000, seconds=1.0)` — убирает одинаковые сообщения
(тот же логгер, уровень и текст) в течение `seconds`. Нужен `cachetools`.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import DeduplicationFilter

log = get_logger("app")
log.filters.add(DeduplicationFilter(seconds=5))
log.info("одно и то же")
log.info("одно и то же")
```

Вывод:

```text
[дата время] app | INFO: одно и то же
```

## Объединение фильтров: `&`, `|`, `~`

| Запись   | Запись проходит, если      |
| -------- | -------------------------- |
| `a & b`  | пропустили оба фильтра     |
| `a \| b` | пропустил хотя бы один     |
| `~a`     | фильтр `a` её не пропустил |

Приоритет как в Python: сначала `~`, затем `&`, затем `|`. Порядок можно задать
скобками.

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.filters import LevelFilter, TagFilter

errors = LevelFilter(min_level=Level.ERROR)
db = TagFilter(include=["db"])
health = TagFilter(include=["health"])

log = get_logger("app")
log.filters.add((errors | db) & ~health)

log.info("обычное")
log.info("запрос", tags=["db"])
log.error("сбой")
log.error("проверка", tags=["health"])
```

Вывод:

```text
[дата время] app | INFO: запрос
[дата время] app | ERROR: сбой
```

Вычисление идёт слева направо и останавливается, как только ответ известен: в
`a & b` фильтр `b` не вызывается, если `a` отбросил запись, а в `a | b` — если `a`
её пропустил. Это важно для фильтров с состоянием (`RateLimitFilter`,
`CooldownFilter`, `DeduplicationFilter`): ставьте их в `&` правее простых условий,
чтобы отброшенные записи не расходовали лимит.

Пишите именно `&` и `|`, а не `and` и `or`: выражение `a and b` молча вернёт
только `b`.

## CallbackFilter

`CallbackFilter(fn, on_error="raise")` — ваше условие. `on_error`: `"pass"` —
пропустить при сбое, `"drop"` — отбросить, `"raise"` — передать ошибку дальше.
При `"pass"` и `"drop"` сведения об ошибке также выводятся в `stderr`.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import CallbackFilter

record = get_logger("app").info("привет")
print(CallbackFilter(lambda r: len(r.message) > 3).filter(record))
print(CallbackFilter(lambda r: 1 / 0, on_error="pass").filter(record))
print(CallbackFilter(lambda r: 1 / 0, on_error="drop").filter(record))
```

Вывод:

```text
[дата время] app | INFO: привет
True
True
False
```

## Если фильтр упал

Исключение внутри фильтра выводится в `stderr`, а запись **отбрасывается**: фильтром
логгера или общим фильтром — целиком, фильтром обработчика — только для этого
обработчика.

Свой фильтр — по [шаблону](templates/interfaces/filters.md).
