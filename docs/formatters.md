# Форматтеры

**Форматтер** превращает запись в строку, то есть отвечает за _внешний вид_. Его
задают обработчику (`formatter=...`) или логгеру (`log.formatter.set(...)`) — тогда
им пользуются обработчики без своего.

| Класс               | Что получится                               |
| ------------------- | ------------------------------------------- |
| `SimpleFormatter`   | строка по вашему шаблону                    |
| `PlainFormatter`    | только текст сообщения                      |
| `JSONFormatter`     | JSON                                        |
| `YAMLFormatter`     | YAML                                        |
| `HTMLFormatter`     | HTML                                        |
| `RegexFormatter`    | текст после замены по регулярному выражению |
| `CallbackFormatter` | то, что вернёт ваша функция                 |

Форматтер можно вызвать и напрямую: `formatter.format(record)` — так удобно его
пробовать.

## SimpleFormatter

`SimpleFormatter(template, date_format=None, time_format=None, colored=False, show_traceback=True)`.
Шаблон по умолчанию:

```text
[${date} ${time}] ${logger_name} | ${level_name}: ${message}
```

| Переменная                                                      | Значение           |
| --------------------------------------------------------------- | ------------------ |
| `${message}`                                                    | текст              |
| `${level}`, `${level_name}`, `${level_value}`, `${level_emoji}` | уровень            |
| `${logger}`, `${logger_name}`, `${logger_id}`                   | логгер             |
| `${date}`, `${time}`, `${datetime}`                             | дата и время (UTC) |
| `${context}`, `${tags}`, `${flags}`                             | данные записи      |
| `${file}`, `${function}`, `${line}`                             | место вызова       |
| `${sequence_id}`                                                | номер записи       |

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log = get_logger("app")
log.handlers.clear()
log.handlers.add(
    StreamHandler(
        formatter=SimpleFormatter(
            "${date} ${level_emoji} ${logger_name}: ${message} ${unknown}",
            date_format="%d.%m.%Y",
            colored=True,
        )
    )
)
log.info("привет")
```

Вывод:

```text
… ℹ️ app: привет ${unknown}
```

Неизвестная переменная остаётся в строке как есть. `time_format` задаётся так же,
как `date_format`, например `"%H:%M:%S"`.

## PlainFormatter

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import PlainFormatter

record = get_logger("app").info("привет")
print(PlainFormatter().format(record))
```

Вывод:

```text
[дата время] app | INFO: привет
привет
```

`PlainFormatter` и `RegexFormatter` тоже принимают `show_traceback`. У
`RegexFormatter` замена действует и на traceback.

## JSONFormatter, YAMLFormatter, HTMLFormatter

Эти три выводят **поля записи** и принимают одинаковые параметры:

| Параметр    | Значение                            |
| ----------- | ----------------------------------- |
| `include`   | оставить только эти поля            |
| `exclude`   | убрать эти поля                     |
| `rename`    | переименовать: `{"message": "msg"}` |
| `sort_keys` | сортировать по имени                |

`include` и `exclude` используют исходные имена [полей записи](record.md).

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import JSONFormatter

record = get_logger("app").info("привет", context={"id": 1}, tags=["a"])

formatter = JSONFormatter(
    include=["message", "tags", "context"],
    rename={"message": "msg"},
    sort_keys=True,
)
print(formatter.format(record))
print(len(JSONFormatter(exclude=["frame"]).format(record)) > 100)
```

Вывод:

```text
…
…"msg"…
True
```

YAML требует пакет `PyYAML`. Если он собран с `libyaml`, используется быстрый
`CSafeDumper`, иначе `SafeDumper`:

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import YAMLFormatter

record = get_logger("app").info("привет", tags=["a"])
print(YAMLFormatter(include=["message", "tags"]).format(record), end="")
```

Вывод:

```text
[дата время] app | INFO: привет
message: привет
tags:
- a
```

`HTMLFormatter(template="table")` строит таблицу, `"pre"` — блок `<pre>` с JSON.

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import HTMLFormatter

record = get_logger("app").info("<b>")
print(HTMLFormatter(include=["message"]).format(record))
print(HTMLFormatter("pre").format(record)[:5])
```

Вывод:

```text
[дата время] app | INFO: <b>
<table><tr><th>message</th><td>&lt;b&gt;</td></tr></table>
<pre>
```

Что нужно знать:

- `context` и `flags` выводятся объектами; значения неизвестных типов — строками,
  а ссылка объекта на самого себя — как `<recursion>`;
- `exception_info` — это `null` или объект с ключами `type`, `message`, `traceback`;
- `level` выглядит как `ℹ️INFO[50]`;
- `HTMLFormatter("pre")` не учитывает `include`, `exclude`, `rename`, `sort_keys`.

## Если нужен JSON с настоящими объектами

```python
import json

from turboprint_logger import get_logger
from turboprint_logger.formatters import CallbackFormatter
from turboprint_logger.handlers import StreamHandler


def as_json(record):
    data = {"message": record.message, "context": dict(record.context)}
    return json.dumps(data, ensure_ascii=False, default=str)


log = get_logger("app")
log.handlers.clear()
log.handlers.add(StreamHandler(formatter=CallbackFormatter(as_json)))
log.info("привет", context={"id": 1})
```

Вывод:

```text
{"message": "привет", "context": {"id": 1}}
```

## RegexFormatter

`RegexFormatter(pattern, replacement="", flags=0)` — берёт только сообщение и
заменяет найденное. `flags` — флаги модуля `re`.

```python
import re

from turboprint_logger import get_logger
from turboprint_logger.formatters import RegexFormatter

record = get_logger("app").info("Карта 1234567812345678")
print(RegexFormatter(r"\d{16}", "[скрыто]").format(record))
print(RegexFormatter(r"карта", "Счёт", re.IGNORECASE).format(record))
```

Вывод:

```text
[дата время] app | INFO: Карта 1234567812345678
Карта [скрыто]
Счёт 1234567812345678
```

## CallbackFormatter

`CallbackFormatter(fn, on_error=None)` — ваша функция получает запись и возвращает
строку. `on_error(record, exc)` вызывается, если функция упала; если его нет или он
сам упал, сообщение об ошибке выводится ещё и в `stderr`.

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import CallbackFormatter

record = get_logger("app").info("привет")

print(CallbackFormatter(lambda r: r.message.upper()).format(record))
safe = CallbackFormatter(lambda r: 1 / 0, on_error=lambda r, e: f"сбой: {e}")
print(safe.format(record))
print(CallbackFormatter(lambda r: 1 / 0).format(record))
```

Вывод:

```text
[дата время] app | INFO: привет
ПРИВЕТ
сбой: division by zero
<formatter_error: ZeroDivisionError: division by zero>
```

## Traceback

Готовые форматтеры печатают traceback сами, если у записи есть исключение.

```python
from turboprint_logger import get_logger

log = get_logger("app")

try:
    1 / 0
except ZeroDivisionError:
    log.exception("расчёт не удался")
```

Вывод:

```text
[дата время] app | ERROR: расчёт не удался
Traceback (most recent call last):
ZeroDivisionError: division by zero
```

Убрать его: `SimpleFormatter(show_traceback=False)`, а для JSON, YAML и HTML —
`exclude=["exception_info"]`.

Свой класс форматтера — по [шаблону](templates/interfaces/formatters.md).
