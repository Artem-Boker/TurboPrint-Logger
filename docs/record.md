# Record: запись лога

`Record` — это одно сообщение со всеми подробностями. Его получают фильтры,
процессоры, форматтеры и обработчики, а также возвращают методы логгера.

## Поля

| Поле                                   | Что внутри                    | Можно менять в процессоре |
| -------------------------------------- | ----------------------------- | :-----------------------: |
| `message`                              | текст                         |            да             |
| `level`                                | уровень `LevelType`           |            да             |
| `context`                              | словарь данных                |            да             |
| `tags`                                 | множество тегов               |            да             |
| `flags`                                | словарь флагов                |            да             |
| `exception_info`                       | тройка как у `sys.exc_info()` |            да             |
| `logger`                               | логгер                        |            нет            |
| `sequence_id`                          | порядковый номер записи       |            нет            |
| `logger_id`                            | номер логгера                 |            нет            |
| `file`, `function`, `line`             | место вызова                  |            нет            |
| `frame`                                | кадр стека                    |            нет            |
| `date_time`                            | время в UTC                   |            нет            |
| `host_name`, `process_id`, `thread_id` | компьютер, процесс, поток     |            нет            |

```python
from turboprint_logger import get_logger


def pay():
    return get_logger("shop").info("оплата", flags={"test": True, "slow": False})


record = pay()
print(record.message, record.level.name, record.logger.name)
print(record.function, record.line > 0, record.file.endswith(".py"))
print(record.date_time.tzname())
print(record.enabled_flags, record.disabled_flags)
print(record.record_mode)
```

Вывод:

```text
[дата время] shop | INFO: оплата
оплата INFO shop
pay True True
UTC
{'test'} {'slow'}
readonly
```

## Методы

- `copy()` — независимая копия записи; копия записи `readonly` тоже только для чтения;
- `to_dict()` — все поля словарём.

```python
from turboprint_logger import get_logger

record = get_logger("app").info("привет")
clone = record.copy()
print(clone is record, clone.message)
print(record.to_dict()["message"])
```

Вывод:

```text
[дата время] app | INFO: привет
False привет
привет
```

## Изменять можно только в процессоре

После процессоров запись доступна только для чтения.

```python
from turboprint_logger import get_logger
from turboprint_logger.exceptions.core import RecordMutationError

record = get_logger("app").info("привет")
try:
    record.message = "другое"
except RecordMutationError as exc:
    print(exc)
```

Вывод:

```text
[дата время] app | INFO: привет
Cannot set 'message': record is read-only
```

Поле `frame` удерживает локальные переменные функции, поэтому не копите записи
долго — сохраняйте только нужные значения.

## `Record` в своих функциях

Класс `Record` удобно указывать как тип — редактор кода будет подсказывать поля:

```python
from turboprint_logger import Record, get_logger
from turboprint_logger.handlers import CallbackHandler


def show(record: Record) -> None:
    print(f"{record.level.name}: {record.message}")


log = get_logger("app")
log.handlers.clear()
log.handlers.add(CallbackHandler(show))
log.info("привет")
```

Вывод:

```text
INFO: привет
```
