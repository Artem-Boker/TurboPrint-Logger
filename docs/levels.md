# Уровни

**Уровень** — это важность сообщения, выраженная числом. Логгер с порогом `INFO`
(50) покажет всё с числом 50 и больше, а остальное пропустит.

## Все стандартные уровни

| Уровень       | Число | Когда использовать            |
| ------------- | ----: | ----------------------------- |
| `NOTSET`      |     0 | порог «пропускать всё»        |
| `TRACE`       |    10 | мельчайшие шаги выполнения    |
| `VERBOSE`     |    20 | подробности                   |
| `DEBUG`       |    30 | отладка                       |
| `LOG`         |    40 | нейтральная заметка           |
| `INFO`        |    50 | обычные события               |
| `NOTICE`      |    60 | стоит обратить внимание       |
| `SUCCESS`     |    70 | что-то успешно завершилось    |
| `PERFORMANCE` |    80 | замеры скорости               |
| `EVENT`       |    90 | события приложения            |
| `FAIL`        |   100 | действие не удалось           |
| `WARNING`     |   110 | возможна проблема             |
| `SECURITY`    |   120 | всё о безопасности            |
| `ERROR`       |   130 | ошибка                        |
| `AUDIT`       |   140 | кто и что сделал              |
| `CRITICAL`    |   150 | серьёзная ошибка              |
| `ALERT`       |   160 | нужна срочная реакция         |
| `FATAL`       |   170 | программа не может продолжать |
| `EMERGENCY`   |   180 | авария всей системы           |

## Записать с любым уровнем

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.NOTSET)

for level in Level.standard_levels():
    log.log(level, f"пример уровня {level.name}")
```

Вывод:

```text
[дата время] app | NOTSET: пример уровня NOTSET
[дата время] app | TRACE: пример уровня TRACE
[дата время] app | VERBOSE: пример уровня VERBOSE
[дата время] app | DEBUG: пример уровня DEBUG
[дата время] app | LOG: пример уровня LOG
[дата время] app | INFO: пример уровня INFO
[дата время] app | NOTICE: пример уровня NOTICE
[дата время] app | SUCCESS: пример уровня SUCCESS
[дата время] app | PERFORMANCE: пример уровня PERFORMANCE
[дата время] app | EVENT: пример уровня EVENT
[дата время] app | FAIL: пример уровня FAIL
[дата время] app | WARNING: пример уровня WARNING
[дата время] app | SECURITY: пример уровня SECURITY
[дата время] app | ERROR: пример уровня ERROR
[дата время] app | AUDIT: пример уровня AUDIT
[дата время] app | CRITICAL: пример уровня CRITICAL
[дата время] app | ALERT: пример уровня ALERT
[дата время] app | FATAL: пример уровня FATAL
[дата время] app | EMERGENCY: пример уровня EMERGENCY
```

(Показана часть строк.)

В `log()` передают **объект** уровня. Строка `log.log("INFO", ...)` вызовет
`AttributeError`.

## Порог вывода

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.WARNING)

print(log.level.get().name)
print(log.level.passed_level(Level.INFO), log.level.passed_level(Level.ERROR))

with log.level.temporary(Level.TRACE):       # только внутри блока
    log.log(Level.TRACE, "подробности")
log.log(Level.TRACE, "уже не видно")
```

Вывод:

```text
WARNING
False True
[дата время] app | TRACE: подробности
```

## Объект уровня: `LevelType`

```python
from turboprint_logger import Level, LevelType

info = Level.INFO
print(isinstance(info, LevelType))
print(info.name, info.value, info.emoji)
print(repr(info.color))                      # управляющий код цвета
print(info.passed_level(Level.ERROR))        # пройдёт ли ERROR порог INFO
print(info == Level.INFO, info)
```

Вывод:

```text
True
INFO 50 ℹ️
'\x1b[94m'
True
True ℹ️INFO[50]
```

## Найти уровень

```python
from turboprint_logger import Level

print(Level.get_by_name("error").value)      # регистр не важен
print(Level.get_by_value(70).name)
print(Level.get_by_name("nothing"))
print(len(Level.standard_levels()), Level.custom_levels())
```

Вывод:

```text
130
SUCCESS
None
19 []
```

## Свой уровень

`Level.register(name, value, color=..., emoji_alias=None)` создаёт уровень.
`Level.unregister(имя_или_число)` удаляет его.

```python
from colorama import Fore

from turboprint_logger import Level, get_logger

payment = Level.register("payment", 125, color=Fore.GREEN, emoji_alias="money_bag")
get_logger("app").log(payment, "Платёж принят")

print(payment.name, payment.emoji)
print([level.name for level in Level.custom_levels()])
print(Level.unregister("PAYMENT"), Level.unregister("INFO"))
```

Вывод:

```text
[дата время] app | PAYMENT: Платёж принят
PAYMENT 💰…
['PAYMENT']
True False
```

Правила: имя и число не должны совпадать с существующими, число не отрицательное,
цвет не пустой. Стандартные уровни удалить нельзя.
