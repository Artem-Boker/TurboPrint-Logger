# Levels

A **level** is the importance of a message expressed as a number. A logger with
the `INFO` (50) threshold shows everything numbered 50 and above and skips the
rest.

## All standard levels

| Level | Number | When to use |
| ------------- | ----: | ----------------------------- |
| `NOTSET` | 0 | the “let everything through” threshold |
| `TRACE` | 10 | the finest execution steps |
| `VERBOSE` | 20 | details |
| `DEBUG` | 30 | debugging |
| `LOG` | 40 | a neutral note |
| `INFO` | 50 | ordinary events |
| `NOTICE` | 60 | worth paying attention to |
| `SUCCESS` | 70 | something finished successfully |
| `PERFORMANCE` | 80 | operation timings |
| `EVENT` | 90 | application events |
| `FAIL` | 100 | an action failed |
| `WARNING` | 110 | a possible problem |
| `SECURITY` | 120 | anything about security |
| `ERROR` | 130 | an error |
| `AUDIT` | 140 | who did what |
| `CRITICAL` | 150 | a serious error |
| `ALERT` | 160 | urgent reaction needed |
| `FATAL` | 170 | the program cannot continue |
| `EMERGENCY` | 180 | failure of the whole system |

## Log with any level

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.NOTSET)

for level in Level.standard_levels():
    log.log(level, f"example of level {level.name}")
```

Output:

```text
[date time] app | NOTSET: example of level NOTSET
[date time] app | TRACE: example of level TRACE
[date time] app | VERBOSE: example of level VERBOSE
[date time] app | DEBUG: example of level DEBUG
[date time] app | LOG: example of level LOG
[date time] app | INFO: example of level INFO
[date time] app | NOTICE: example of level NOTICE
[date time] app | SUCCESS: example of level SUCCESS
[date time] app | PERFORMANCE: example of level PERFORMANCE
[date time] app | EVENT: example of level EVENT
[date time] app | FAIL: example of level FAIL
[date time] app | WARNING: example of level WARNING
[date time] app | SECURITY: example of level SECURITY
[date time] app | ERROR: example of level ERROR
[date time] app | AUDIT: example of level AUDIT
[date time] app | CRITICAL: example of level CRITICAL
[date time] app | ALERT: example of level ALERT
[date time] app | FATAL: example of level FATAL
[date time] app | EMERGENCY: example of level EMERGENCY
```

(Only part of the lines is shown.)

You can pass to `log()` a level object, its name (`"info"`, case-insensitive) or
a number (`50`). An unknown name or number raises `InvalidLevelError`, another
type raises `InvalidLevelTypeError`.

## Output threshold

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.WARNING)

print(log.level.get().name)
print(log.level.passed_level(Level.INFO), log.level.passed_level(Level.ERROR))

with log.level.temporary(Level.TRACE):       # only inside the block
    log.log(Level.TRACE, "details")
log.log(Level.TRACE, "no longer visible")
```

Output:

```text
WARNING
False True
[date time] app | TRACE: details
```

## The level object: `LevelType`

```python
from turboprint_logger import Level, LevelType

info = Level.INFO
print(isinstance(info, LevelType))
print(info.name, info.value, info.emoji)
print(repr(info.color))                      # color escape code
print(info.passed_level(Level.ERROR))        # would ERROR pass the INFO threshold
print(info == Level.INFO, info)
```

Output:

```text
True
INFO 50 ℹ️
'\x1b[94m'
True
True ℹ️INFO[50]
```

## Find a level

```python
from turboprint_logger import Level

print(Level.get_by_name("error").value)      # case-insensitive
print(Level.get_by_value(70).name)
print(Level.get_by_name("nothing"))
print(len(Level.standard_levels()), Level.custom_levels())
```

Output:

```text
130
SUCCESS
None
19 []
```

## Your own level

`Level.register(name, value, color=..., emoji_alias=None)` creates a level.
`Level.unregister(name_or_number)` removes it.

```python
from colorama import Fore

from turboprint_logger import Level, get_logger

payment = Level.register("payment", 125, color=Fore.GREEN, emoji_alias="money_bag")
get_logger("app").log(payment, "Payment accepted")

print(payment.name, payment.emoji)
print([level.name for level in Level.custom_levels()])
print(Level.unregister("PAYMENT"), Level.unregister("INFO"))
```

Output:

```text
[date time] app | PAYMENT: Payment accepted
PAYMENT 💰…
['PAYMENT']
True False
```

Rules: the name and number must not match existing ones, the number must not be
negative, the color must not be empty. Standard levels cannot be removed.
