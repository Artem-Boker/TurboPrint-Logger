# Быстрый старт

За несколько шагов вы научитесь писать сообщения, добавлять к ним данные,
сохранять их в файл и ловить ошибки.

## Шаг 1. Получить логгер

**Логгер** — объект, через который вы пишете сообщения. Его не создают напрямую, а
получают по имени:

```python
from turboprint_logger import get_logger

log = get_logger("shop")
log.info("Магазин открыт")
```

Вывод:

```text
[дата время] shop | INFO: Магазин открыт
```

В строке: дата и время (по UTC), имя логгера, уровень и ваш текст.

## Шаг 2. Выбрать уровень

**Уровень** показывает, насколько сообщение важно. По умолчанию выводится всё от
`INFO` и выше, а отладочные сообщения скрыты.

```python
from turboprint_logger import Level, get_logger

log = get_logger("shop")
log.debug("Это пока не видно")

log.level.set(Level.DEBUG)       # понижаем порог
log.debug("А это уже видно")
log.warning("Товар заканчивается")
log.log(Level.SUCCESS, "Заказ оплачен")   # любой уровень через log()
```

Вывод:

```text
[дата время] shop | DEBUG: А это уже видно
[дата время] shop | WARNING: Товар заканчивается
[дата время] shop | SUCCESS: Заказ оплачен
```

## Шаг 3. Приложить данные

К сообщению можно приложить **контекст** (пары «ключ — значение») и **теги**
(метки). Обычный формат их не показывает, поэтому зададим свой:

```python
from turboprint_logger import get_logger
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log = get_logger("shop")
log.handlers.clear()   # убираем стандартный вывод, чтобы не было дублей
log.handlers.add(
    StreamHandler(formatter=SimpleFormatter("${level_name}: ${message} ${context}"))
)

log.info("Заказ создан", context={"order_id": 15, "total": 990}, tags=["order"])
```

Вывод:

```text
INFO: Заказ создан {'order_id': 15, 'total': 990}
```

## Шаг 4. Записать в файл

**Обработчик** решает, куда отправить сообщение. Добавим запись в файл:

```python
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.handlers import FileHandler

log = get_logger("shop")
file_handler = FileHandler("logs/shop.log")   # папка logs создастся сама
log.handlers.add(file_handler)

log.info("Это сообщение будет и на экране, и в файле")
log.flush()                                   # дописать всё на диск

print(Path("logs/shop.log").read_text(encoding="utf-8"))
log.shutdown()                                # закрыть файл в конце работы
```

Вывод:

```text
[дата время] shop | INFO: Это сообщение будет и на экране, и в файле
[дата время] shop | INFO: Это сообщение будет и на экране, и в файле
```

Первая строка — вывод на экран, вторая — содержимое файла.

## Шаг 5. Поймать ошибку

```python
from turboprint_logger import get_logger

log = get_logger("shop")

try:
    1 / 0
except ZeroDivisionError:
    log.exception("Не удалось посчитать скидку")
```

Вывод:

```text
[дата время] shop | ERROR: Не удалось посчитать скидку
Traceback (most recent call last):
ZeroDivisionError: division by zero
```

`exception()` вызывают внутри `except`: сведения об ошибке сохраняются в записи.
Traceback печатается под сообщением, подробнее — в
[форматтерах](formatters.md#traceback).

## Что дальше

[Словарь терминов](glossary.md) · [Логгеры](loggers.md) ·
[Обработчики](handlers.md) · [Конфигурация из файла](configuration.md)
