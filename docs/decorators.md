# Декораторы

**Декоратор** — строка `@что-то(...)` над функцией. Он добавляет ей поведение, не
меняя её кода: например, записывает в лог, сколько она работала.

Все четыре декоратора:

- работают с обычными и `async`-функциями;
- пишутся **со скобками**;
- принимают `logger` — имя или объект `Logger`; без него используется `root`.

Поля `file` и `function` в записи указывают на место, **откуда вызвали** функцию.

## timed: сколько работала функция

`timed(logger=None, level=Level.EVENT, message="${function} executed in ${duration}s", duration_round=3)`

```python
from turboprint_logger.decorators import timed


@timed(logger="app", message="${function}: ${duration} с", duration_round=1)
def build():
    return "готово"


print(build())
```

Вывод:

```text
[дата время] app | EVENT: build: 0.0 с
готово
```

Время записывается, даже если функция упала. Для генераторов и асинхронных
генераторов `timed` и `event` измеряют весь перебор, а не создание объекта.

## event: вход, выход и ошибки

| Параметр        | По умолчанию                                           |
| --------------- | ------------------------------------------------------ |
| `level`         | `Level.EVENT`                                          |
| `error_level`   | `Level.ERROR`                                          |
| `arg_parser`    | `repr` — как показывать аргументы                      |
| `entry_message` | `Calling ${function}(${args})`                         |
| `exit_message`  | `${function} returned ${result} in ${duration}s`       |
| `exc_message`   | `${function} raised ${exception} in ${duration}s`      |
| прочие имена    | попадают в контекст (кроме `level`, `message`, `tags`) |

```python
from turboprint_logger.decorators import event


@event(logger="app", service="math")
def divide(a, b=1):
    return a / b


divide(6, b=2)
try:
    divide(1, b=0)
except ZeroDivisionError:
    print("исключение дошло до вас")
```

Вывод:

```text
[дата время] app | EVENT: Calling divide(6, b=2)
[дата время] app | EVENT: divide returned 3.0 in …
[дата время] app | EVENT: Calling divide(1, b=0)
[дата время] app | ERROR: divide raised ZeroDivisionError('division by zero') in …
исключение дошло до вас
```

Если `arg_parser` или `repr` результата падает, вместо значения пишется
`<unprintable ТипОбъекта>`, а функция выполняется как обычно.

> Аргументы и результат записываются целиком, `SecurityProcessor` не спрячет их в
> тексте. Не применяйте `event` к функциям с паролями.

## retry: повторить при неудаче

Полезен для сети и других «капризных» операций.

| Параметр                           | По умолчанию   | Значение                      |
| ---------------------------------- | -------------- | ----------------------------- |
| `max_attempts`                     | `3`            | всего попыток                 |
| `delay`                            | `1.0`          | пауза после первой неудачи, с |
| `backoff`                          | `2.0`          | во сколько раз растёт пауза   |
| `exceptions`                       | `(Exception,)` | при каких ошибках повторять   |
| `warning_level`, `warning_message` | `WARNING`      | неудачная попытка             |
| `success_level`, `success_message` | `SUCCESS`      | успех после повторов          |
| `error_level`, `error_message`     | `ERROR`        | все попытки провалены         |

```python
from turboprint_logger.decorators import retry

calls = []


@retry(max_attempts=3, delay=0.1, exceptions=(OSError,), logger="app")
def fetch():
    calls.append(1)
    if len(calls) < 2:
        raise OSError("нет связи")
    return "данные"


print(fetch())
```

Вывод:

```text
[дата время] app | WARNING: Attempt 1 for fetch failed[OSError]: нет связи
[дата время] app | SUCCESS: fetch succeeded after 2 attempt
данные
```

Если не помогли все попытки, выбрасывается `RetryLimitExceededError`, а исходная
ошибка лежит в `__cause__`:

```python
from turboprint_logger.decorators import retry
from turboprint_logger.exceptions.decorators import RetryLimitExceededError


@retry(max_attempts=2, delay=0, logger="app", error_message="${function}: сдаюсь")
def broken():
    raise OSError("нет связи")


try:
    broken()
except RetryLimitExceededError as exc:
    print("причина:", exc.__cause__)
```

Вывод:

```text
[дата время] app | WARNING: Attempt 1 for broken failed[OSError]: нет связи
[дата время] app | WARNING: Attempt 2 for broken failed[OSError]: нет связи
[дата время] app | ERROR: broken: сдаюсь
причина: нет связи
```

## deprecated: функция устарела

`deprecated(message=..., logger=None, level=Level.WARNING)`. Предупреждение пишется
при **каждом** вызове.

```python
from turboprint_logger.decorators import deprecated


@deprecated(message="${function} устарела, используйте new_api", logger="app")
def old_api():
    return 1


old_api()
```

Вывод:

```text
[дата время] app | WARNING: old_api устарела, используйте new_api
```

## С асинхронными функциями

```python
import asyncio

from turboprint_logger.decorators import deprecated, event, retry, timed


@timed(logger="app")
@event(logger="app")
@retry(logger="app", delay=0)
@deprecated(logger="app")
async def job():
    await asyncio.sleep(0)
    return 1


print(asyncio.run(job()))
```

Вывод:

```text
[дата время] app | EVENT: Calling job()
[дата время] app | WARNING: The job function has been deprecated and will be removed in a future release.
[дата время] app | EVENT: job returned 1 in 0.0s
[дата время] app | EVENT: job executed in 0.0s
1
```
