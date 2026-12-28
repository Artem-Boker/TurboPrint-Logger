# Логгеры

**Логгер** — объект, через который вы пишете сообщения. Обычно на каждую часть
программы заводят свой: `shop.cart`, `shop.payment`. Тогда по имени видно, откуда
пришло сообщение, и каждую часть можно настраивать отдельно.

## Получить логгер

`get_logger(name="root", config=None, container=None)` возвращает логгер с этим
именем. Если его ещё нет — создаёт.

```python
from turboprint_logger import Config, Level, Logger, get_logger

first = get_logger("app", Config(level=Level.DEBUG))
second = get_logger("app")               # тот же самый объект
print(first is second)
print(Logger.get_logger("app") is first)  # то же самое через класс
print(get_logger())                       # без имени — корневой root
```

Вывод:

```text
True
True
root
```

- `config` действует **только при создании**. Позже используйте
  [`configure`](#изменить-настройки-configure).
- Писать `Logger()` нельзя: будет `LoggerInstantiationError`.

## Имена

```python
from turboprint_logger import get_logger
from turboprint_logger.exceptions.validation import InvalidLoggerNameError

print(get_logger("  Shop.Cart  ").name)   # пробелы убраны, буквы строчные

try:
    get_logger("__main__")
except InvalidLoggerNameError as exc:
    print("Нельзя:", exc)
```

Вывод:

```text
shop.cart
Нельзя: Invalid logger name: __main__
```

Разрешены латинские буквы, цифры и `_ . -`. Эти три знака не могут стоять в начале,
в конце или два подряд. Поэтому привычное `get_logger(__name__)` не сработает в
запускаемом файле, где `__name__` равно `__main__`.

## Родители и дети

Точка в имени задаёт вложенность: `shop.api` — ребёнок `shop`, а тот — ребёнок
`root`. Недостающие родители создаются сами.

```python
from turboprint_logger import Level, get_logger

parent = get_logger("shop")
parent.level.set(Level.ERROR)

child = get_logger("shop.api")
print(child.parent is parent)
print(child.level.get().name)

parent.level.set(Level.DEBUG)     # позже у родителя
print(child.level.get().name)     # у ребёнка не изменилось
```

Вывод:

```text
True
ERROR
ERROR
```

Ребёнок без своего уровня копирует явно заданный уровень родителя **один раз, при
создании**. Если у родителя уровень взят из `defaults`, ребёнок берёт текущий
`defaults.level`. Пустой список в `Config` (например `Config(handlers=[])`) означает
«без обработчиков».

## Что передаётся по цепочке

| Что         | Берётся у родителей? |
| ----------- | -------------------- |
| Процессоры  | да                   |
| Фильтры     | да                   |
| Обработчики | **нет**, только свои |

Новый логгер получает обработчики из значений по умолчанию своего
[контейнера](containers.md). Отключить наследование: `propagate = False`.

```python
from turboprint_logger import get_logger
from turboprint_logger.filters import TagFilter

get_logger("shop").filters.add(~TagFilter(include=["noise"]))
child = get_logger("shop.api")

print(child.info("шум", tags=["noise"]) is None)   # фильтр родителя отбросил
child.propagate = False                            # больше не смотрим на родителей
print(child.info("шум", tags=["noise"]) is None)
```

Вывод:

```text
True
[дата время] shop.api | INFO: шум
False
```

## Методы записи

| Метод                 | Уровень                           |
| --------------------- | --------------------------------- |
| `debug(message)`      | DEBUG                             |
| `info(message)`       | INFO                              |
| `warning(message)`    | WARNING                           |
| `error(message)`      | ERROR                             |
| `critical(message)`   | CRITICAL                          |
| `exception(message)`  | ERROR + сведения о текущей ошибке |
| `log(level, message)` | любой                             |

`level` в `log()` — это `Level.INFO`, имя `"info"` (регистр не важен) или число `50`.
Для неизвестного имени или числа будет `InvalidLevelError`, для другого типа —
`InvalidLevelTypeError`, даже если логгер выключен.

Все принимают по имени `tags`, `flags`, `context`; все, кроме `exception`, — ещё и
`exception_info`. Возвращают [запись](record.md) или `None`, если сообщение не
прошло.

```python
import sys

from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.DEBUG)

log.debug("debug")
log.info("info", tags=["a"], flags={"fast": True}, context={"id": 1})
log.warning("warning")
log.error("error")
log.critical("critical")
log.log(Level.AUDIT, "audit")
log.log("notice", "по имени")
log.log(130, "по числу")

try:
    int("abc")
except ValueError:
    first = log.exception("через exception()")
    second = log.error("то же вручную", exception_info=sys.exc_info())
    print(first.exception_info[0].__name__, second.exception_info[0].__name__)

print(log.log(Level.TRACE, "ниже порога"))
```

Вывод:

```text
[дата время] app | DEBUG: debug
[дата время] app | INFO: info
[дата время] app | WARNING: warning
[дата время] app | ERROR: error
[дата время] app | CRITICAL: critical
[дата время] app | AUDIT: audit
[дата время] app | ERROR: через exception()
[дата время] app | ERROR: то же вручную
ValueError ValueError
None
```

## Свойства

```python
from turboprint_logger import get_logger

log = get_logger("app.db")
print(log.name)
print(log.parent.name)
print(log.container.name)
print(type(log.logger_id).__name__)   # порядковый номер логгера
print(log.propagate)
```

Вывод:

```text
app.db
app
default
int
True
```

Изменять можно только `propagate`.

## Менеджеры логгера

Каждую настройку хранит свой **менеджер** — атрибут логгера.

| Атрибут                    | Что хранит          | Подробно                         |
| -------------------------- | ------------------- | -------------------------------- |
| `level`                    | порог важности      | [levels](levels.md#порог-вывода) |
| `formatter`                | формат по умолчанию | [formatters](formatters.md)      |
| `handlers`                 | обработчики         | [handlers](handlers.md)          |
| `filters`                  | фильтры             | [filters](filters.md)            |
| `processors`               | процессоры          | [processors](processors.md)      |
| `context`, `tags`, `flags` | данные всех записей | [context](context.md)            |
| `status`                   | выключатели         | ниже                             |
| `metrics`                  | счётчики            | ниже                             |

У списков (`handlers`, `filters`, `processors`) общие действия:

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import NullHandler

log = get_logger("app")
extra = NullHandler()

log.handlers.add(extra)
print(len(log.handlers), extra in log.handlers)
print(log.handlers.get()[-1] is extra)
print(log.handlers.remove(extra), log.handlers.remove(extra))

with log.handlers.temporary(NullHandler()):   # временно ЗАМЕНИТЬ все
    log.info("никуда не выведется")
log.info("снова видно")

log.handlers.clear()
print(len(log.handlers))
```

Вывод:

```text
2 True
True
True False
[дата время] app | INFO: снова видно
0
```

`temporary(..., replace=False)` не заменяет, а добавляет на время блока.

Временное значение любого `temporary` видно только текущему потоку или задаче
`asyncio`; новые потоки его не видят. Изменения, сделанные внутри блока, отменяются
при выходе из него.

## Статус: выключатели

| Выключатель       | Что отключает                                   |
| ----------------- | ----------------------------------------------- |
| `logger`          | весь логгер                                     |
| `handlers`        | свои обработчики                                |
| `filters`         | свои фильтры (записи перестают ими проверяться) |
| `global_handlers` | общие обработчики контейнера                    |
| `global_filters`  | общие фильтры контейнера                        |

```python
from turboprint_logger import get_logger

log = get_logger("app")
switch = log.status.logger

switch.disable()
print(log.info("тишина"))
switch.enable()
print(switch.toggle(), switch.toggle())   # переключить туда и обратно
switch.set(True)
print(switch.enabled, switch.get(), bool(switch))

with switch.temporary(status=False):
    log.info("внутри блока не видно")
log.info("снаружи видно")
```

Вывод:

```text
None
False True
True True True
[дата время] app | INFO: снаружи видно
```

## Метрики: сколько было сообщений

Считаются записи, прошедшие уровень и фильтры.

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.info("раз")
log.info("два")
log.error("три")

print({level.name: n for level, n in log.metrics.items().items()})
print(dict(log.metrics.get()))          # ключи — числа уровней
print(log.metrics.total())

log.metrics.add(Level.ERROR)            # изменить счётчик вручную
log.metrics.subtract(Level.INFO)
print(dict(log.metrics.get()))

log.metrics.reset(Level.ERROR)
print(log.metrics.total())
log.metrics.reset()                     # обнулить всё
print(log.metrics.total())
```

Вывод:

```text
[дата время] app | INFO: раз
[дата время] app | INFO: два
[дата время] app | ERROR: три
{'INFO': 2, 'ERROR': 1}
{50: 2, 130: 1}
3
{50: 1, 130: 2}
1
0
```

## Изменить настройки: `configure`

`Config` — набор настроек. Все поля необязательны, меняются только заданные.

| Поле                                | Значение                       |
| ----------------------------------- | ------------------------------ |
| `level`                             | уровень: объект, имя или число |
| `formatter`                         | форматтер                      |
| `handlers`, `filters`, `processors` | списки, **заменяют** прежние   |
| `context`                           | словарь, **дополняет** прежний |
| `tags`, `flags`                     | заменяют прежние               |
| `propagate`                         | наследовать ли от родителей    |
| `status`                            | включён ли логгер              |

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
log.debug("настроено")
```

Вывод:

```text
DEBUG настроено
```

`configure` закрывает обработчики, которые были заменены.

## Копия логгера: `clone`

```python
from turboprint_logger import get_logger

log = get_logger("app")
log.tags.add("v2")

copy = log.clone()                 # имя по умолчанию: app.clone
other = log.clone("worker")
print(copy.name, other.name, sorted(other.tags.get()))
```

Вывод:

```text
app.clone worker ['v2']
```

Копия использует **те же объекты** обработчиков. `shutdown()` одного из них не
закрывает общий обработчик. Если переданное в `clone` имя занято, возникает
`LoggerAlreadyExistsError`; имя по умолчанию получает номер (`app.clone2`).

## Очистка и завершение

| Метод        | Действие                                                         |
| ------------ | ---------------------------------------------------------------- |
| `clear()`    | убрать обработчики, фильтры, процессоры, контекст, теги, флаги   |
| `flush()`    | дописать буферы обработчиков                                     |
| `shutdown()` | `flush`, закрыть обработчики, выключить логгер, обнулить метрики |

```python
from turboprint_logger import get_logger

log = get_logger("app")
log.tags.add("x")
log.clear()
print(len(log.handlers), len(log.tags))

log.flush()
log.shutdown()
print(log.status.logger.enabled, log.info("после shutdown"))
```

Вывод:

```text
0 0
False None
```

## Что происходит с сообщением

1. Проверяются статус и уровень логгера.
2. Создаётся запись с контекстом, тегами и флагами.
3. Работают `start` процессоров: общих, затем своих и родительских.
4. Общие фильтры, затем свои и родительские.
5. Увеличиваются метрики.
6. Общие обработчики, затем свои.
7. Работают `end` процессоров в обратном порядке.

Если фильтр отбросил запись, шаги 5–7 не выполняются.
