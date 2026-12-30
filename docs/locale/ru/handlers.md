# Обработчики

**Обработчик** решает, *куда* отправить запись: на экран, в файл, в вашу функцию.
У одного логгера их может быть несколько.

## Общее для всех

| Параметр | Значение |
| ----------- | ---------------------------------------------------- |
| `level` | свой порог обработчика (по умолчанию `NOTSET` — всё) |
| `formatter` | как оформить строку; без него берётся формат логгера |
| `filters` | фильтры только этого обработчика |

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.filters import TagFilter
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log = get_logger("app")
handler = StreamHandler(
    level=Level.WARNING,
    formatter=SimpleFormatter("!! ${message}"),
    filters=[TagFilter(exclude=["noise"])],
)
log.handlers.clear()
log.handlers.add(handler)

log.info("ниже порога")
log.error("шум", tags=["noise"])
log.error("важное")

log.handlers.remove(handler)   # убрать из списка
handler.close()                # и отдельно закрыть
```

Вывод:

```text
!! важное
```

Ошибка внутри одного обработчика выводится в `stderr` и не мешает остальным.

> Цвет стандартного вывода задан форматтером самого обработчика, поэтому
> `log.formatter.set(...)` на него не влияет. Чтобы сменить вид, очистите
> `log.handlers` и добавьте свой обработчик.

## Какой выбрать

| Нужно | Класс |
| ---------------------------- | -------------------------- |
| Писать на экран | `StreamHandler` |
| Писать на экран пачками | `BufferedStreamHandler` |
| Писать в файл | `FileHandler` |
| Писать в файл и сразу сбрасывать буфер | `SafeFileHandler` |
| Новый файл по размеру | `RotatingFileHandler` |
| Новый файл по времени | `TimedRotatingFileHandler` |
| Разные записи в разные места | `RoutedHandler` |
| Вызвать свою функцию | `CallbackHandler` |
| Никуда не писать | `NullHandler` |

## StreamHandler

`StreamHandler(stream=sys.stdout, level, formatter, filters, end="\n")`. Пишет сразу
в поток — экран или любой объект с методом `write`.

```python
import io

from turboprint_logger import get_logger
from turboprint_logger.formatters import PlainFormatter
from turboprint_logger.handlers import StreamHandler

buffer = io.StringIO()
log = get_logger("app")
log.handlers.clear()
log.handlers.add(StreamHandler(buffer, formatter=PlainFormatter(), end="; "))

log.info("раз")
log.info("два")
print(repr(buffer.getvalue()))
```

Вывод:

```text
'раз; два; '
```

## BufferedStreamHandler

Копит сообщения и выводит пачкой: когда набралось `buffer_size` штук, прошло
`flush_interval` секунд или вызвали `flush()` / `close()`.

`BufferedStreamHandler(stream=sys.stdout, buffer_size=1000, flush_interval=60, ...)`

После `close()` новые записи отбрасываются с сообщением в `stderr`. Убирая обработчик, вызывайте
`close()`: сам по себе он не освободится и не выведет буфер до конца программы.

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import BufferedStreamHandler

log = get_logger("app")
log.handlers.clear()
handler = BufferedStreamHandler(buffer_size=10, flush_interval=30)
log.handlers.add(handler)

log.info("в буфере")
print("пока ничего не выведено")
log.flush()
handler.close()
```

Вывод:

```text
пока ничего не выведено
[дата время] app | INFO: в буфере
```

## FileHandler

Дописывает записи в файл, недостающие папки создаёт сам.

| Параметр | По умолчанию | Значение |
| ------------------ | ------------ | ------------------------------------------------------- |
| `file_path` | обязателен | путь к файлу |
| `separator` | `"\n"` | что ставить после записи |
| `buffer_size` | `None` | `None` — буфер системы, `1` — построчно, больше — байты |
| `flush_interval` | `60` | как часто сбрасывать буфер, секунды |
| `encoding` | `"utf-8"` | кодировка |
| `truncate_on_open` | `False` | очистить файл при открытии |

```python
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.formatters import PlainFormatter
from turboprint_logger.handlers import FileHandler

handler = FileHandler(
    "logs/app.log", formatter=PlainFormatter(), buffer_size=1, truncate_on_open=True
)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)

log.info("первая")
log.info("вторая")
handler.flush()
print(Path("logs/app.log").read_text(encoding="utf-8"), end="")

handler.close()
handler.reopen()          # открыть снова (файл не очищается)
log.info("третья")
handler.close()
print(Path("logs/app.log").read_text(encoding="utf-8"), end="")
```

Вывод:

```text
первая
вторая
первая
вторая
третья
```

После `close()` новые записи не пишутся: в `stderr` появляется сообщение о закрытом
файле. Если запись не удалась, обработчик один раз переоткрывает файл и повторяет.

## SafeFileHandler

Подкласс `FileHandler`, который вызывает `flush()` после каждой записи. Нужен, когда
записи должны сразу попадать в файл, например перед возможным аварийным завершением
программы.

Параметры те же, что у `FileHandler`. Таймер сброса не запускается, поэтому
`flush_interval` ни на что не влияет (но по-прежнему должен быть положительным числом).

`flush()` передаёт данные операционной системе, но не вызывает `fsync`: при отключении
питания или сбое системы последние записи могут пропасть. Сброс после каждой записи
замедляет запись по сравнению с буферизованной.

```python
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.formatters import PlainFormatter
from turboprint_logger.handlers import SafeFileHandler

handler = SafeFileHandler(
    "logs/safe.log", formatter=PlainFormatter(), truncate_on_open=True
)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)

log.info("первая")
log.info("вторая")
print(Path("logs/safe.log").read_text(encoding="utf-8"), end="")   # уже в файле, без flush()
handler.close()
```

Вывод:

```text
первая
вторая
```

## RotatingFileHandler

**Ротация** — это когда заполненный файл откладывают в архив и начинают новый,
чтобы лог не рос бесконечно.

| Параметр | По умолчанию | Значение |
| -------------- | ------------ | ----------------------- |
| `max_bytes` | `None` | предел размера |
| `max_lines` | `None` | предел числа строк |
| `backup_count` | `1` | сколько архивов хранить |
| `compress` | `True` | сжимать архивы в `.gz` |

Обязателен хотя бы один из `max_bytes`, `max_lines`. Параметр `multiprocess`
описан [ниже](#несколько-процессов-и-один-файл). Строки считаются по `separator`. Также есть `separator`,
`buffer_size`, `encoding`, `truncate_on_open` (но не `flush_interval`).

```python
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.handlers import RotatingFileHandler

handler = RotatingFileHandler("logs/app.log", max_lines=2, backup_count=2)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)

for number in range(7):
    log.info(f"строка {number}")
handler.close()

print(sorted(path.name for path in Path("logs").iterdir()))
```

Вывод:

```text
['app.1.log.gz', 'app.2.log.gz', 'app.log']
```

`app.1…` — самый новый архив. Предел проверяется перед записью, поэтому файл может
немного превысить `max_bytes`.

`max_bytes`, `max_lines` и `backup_count` — целые числа не меньше 1, иначе
`InvalidRotationLimitError`. Многострочная запись (например, с traceback) считается
за несколько строк.

## TimedRotatingFileHandler

Начинает новый файл по времени. Параметры: `when`, `interval=1`, `backup_count=1`,
`compress=True`, `multiprocess=False`.

| `when` | Период |
| -------------------- | ------------------------------------------ |
| `"S"` | секунды |
| `"M"` | минуты |
| `"H"` (по умолчанию) | часы |
| `"D"` | сутки |
| `"W"` | недели |
| `"MIDNIGHT"` | в полночь по UTC (`interval` не действует) |

```python
import time
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.handlers import TimedRotatingFileHandler

handler = TimedRotatingFileHandler(
    "logs/timed.log", when="S", interval=1, backup_count=3, compress=False
)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)

log.info("до паузы")
time.sleep(1.2)
log.info("после паузы")
handler.close()

print(sorted(path.name for path in Path("logs").iterdir()))
```

Вывод:

```text
['timed.1.log', 'timed.log']
```

Для нового или пустого файла отсчёт идёт от создания обработчика. Для непустого —
от времени его изменения до ближайшей границы периода, поэтому ротация переживает
перезапуск (для `W` граница приходится на четверг, 00:00 UTC). Ротация происходит при
очередной записи.
Даты в именах архивов нет. `backup_count` должен быть не меньше 1.

## Несколько процессов и один файл

`RotatingFileHandler` и `TimedRotatingFileHandler` принимают `multiprocess=True`.
Тогда запись и ротация выполняются под межпроцессной блокировкой.

```python
from pathlib import Path

from turboprint_logger import get_logger
from turboprint_logger.handlers import RotatingFileHandler

log = get_logger("worker")
log.handlers.clear()
log.handlers.add(
    RotatingFileHandler("shared.log", max_bytes=1_000_000, multiprocess=True)
)
log.info("общий файл")
log.shutdown()

print(sorted(p.name for p in Path().glob("shared.log*")))
```

Вывод:

```text
['shared.log', 'shared.log.lock']
```

* Включайте режим во всех процессах, пишущих в файл, и задавайте одинаковые параметры
  ротации.
* Рядом с логом появляется служебный файл `.lock`.
* Файл открывается и закрывается на каждую запись, поэтому режим медленнее обычного:
  включайте его только когда процессов несколько.

## RoutedHandler

Отправляет запись в первый подходящий обработчик.
`RoutedHandler(routes, default=None, ...)`, где `routes` — список пар
`(условие, обработчик)`.

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.handlers import CallbackHandler, RoutedHandler

router = RoutedHandler(
    [
        (
            lambda r: r.level.value >= Level.ERROR.value,
            CallbackHandler(lambda r: print("в ошибки:", r.message)),
        ),
        (
            lambda r: "db" in r.tags,
            CallbackHandler(lambda r: print("в базу:", r.message)),
        ),
    ],
    default=CallbackHandler(lambda r: print("остальное:", r.message)),
)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(router)

log.error("сбой", tags=["db"])
log.info("запрос", tags=["db"])
log.info("прочее")
router.close()      # закроет все вложенные
```

Вывод:

```text
в ошибки: сбой
в базу: запрос
остальное: прочее
```

`routes` может быть любым перечислением пар, в том числе генератором: маршруты
сохраняются при создании.

## CallbackHandler

Вызывает вашу функцию и передаёт ей сам [`Record`](record.md).
`CallbackHandler(callback, on_close=None, ...)`

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import CallbackHandler

messages = []
handler = CallbackHandler(
    lambda r: messages.append(r.message), on_close=lambda: print("закрыт")
)
log = get_logger("app")
log.handlers.clear()
log.handlers.add(handler)

log.info("в список")
print(messages)
handler.close()
```

Вывод:

```text
['в список']
закрыт
```

Повторный `close()` ничего не делает, `on_close` вызывается один раз.

## NullHandler

Ничего не делает. Полезен, чтобы «заглушить» вывод, например в тестах.

```python
from turboprint_logger import get_logger
from turboprint_logger.handlers import NullHandler

log = get_logger("app")
log.handlers.clear()
log.handlers.add(NullHandler())
log.info("никуда")
print("метрики всё равно считаются:", log.metrics.total())
```

Вывод:

```text
метрики всё равно считаются: 1
```

Свой обработчик — по [шаблону](templates/interfaces/handlers.md). Асинхронных
обработчиков нет.
