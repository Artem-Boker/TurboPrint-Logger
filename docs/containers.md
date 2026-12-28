# Контейнеры

**Контейнер** — отдельный «мир» логгеров: своё дерево, свои настройки по умолчанию и
свои общие обработчики. Обычной программе хватает контейнера `default`. Отдельный
нужен, например, библиотеке, чтобы не менять настройки приложения, и тестам.

## Получить контейнер

```python
from turboprint_logger import Container, get_container, get_default_container

box = get_container("Service")
print(box.name)
print(box is Container.get_container("service"))
print(get_default_container().name, get_container() is get_default_container())
```

Вывод:

```text
service
True
default True
```

Имя `logging` занято. `Container()` напрямую создать нельзя.

| Контейнер   | Обработчики по умолчанию | Порог    |
| ----------- | ------------------------ | -------- |
| `default`   | цветной вывод на экран   | `INFO`   |
| любой новый | **нет**                  | `NOTSET` |

## Первый свой контейнер

У нового контейнера нет обработчиков — без них ничего не выведется.

```python
from turboprint_logger import Level, get_container
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

box = get_container("service")
box.defaults.handlers.add(
    StreamHandler(formatter=SimpleFormatter("[service] ${logger_name}: ${message}"))
)
box.defaults.level.set(Level.DEBUG)

box.get_logger("api").debug("готов")
```

Вывод:

```text
[service] api: готов
```

## `defaults`: значения для новых логгеров

`box.defaults` содержит `level`, `formatter`, `handlers`, `filters`, `processors`,
`context`, `tags`. Они применяются **в момент создания** логгера к тому, что не
задано в его `Config`. Уже созданные логгеры не меняются. Для `level` есть порядок: явный уровень в `Config`,
затем явно заданный уровень родителя, затем `defaults.level`. `flags` и `status` из
`defaults` не применяются.

```python
from turboprint_logger import get_container

box = get_container("demo")
box.defaults.context.update(app="shop")
box.defaults.tags.add("prod")

log = box.get_logger("api")
print(log.context.get(), log.tags.get())
```

Вывод:

```text
{'app': 'shop'} {'prod'}
```

## Настройки по началу имени

`set_default_config_for(префикс, config)` задаёт настройки всем будущим логгерам с
таким началом имени. Побеждает самый длинный подходящий префикс.

```python
from turboprint_logger import Config, Level, get_container

box = get_container("demo")
box.set_default_config_for("db", Config(level=Level.WARNING))
box.set_default_config_for("db.debug", Config(level=Level.TRACE))

print(box.get_logger("db.pool").level.get().name)
print(box.get_logger("db.debug.sql").level.get().name)
```

Вывод:

```text
WARNING
TRACE
```

Если передать `config` прямо в `get_logger`, префиксный не используется совсем.

## `globals`: общее для всех логгеров

`box.globals` действует на все логгеры контейнера, в том числе уже созданные.

```python
from turboprint_logger import get_container
from turboprint_logger.filters import LevelFilter
from turboprint_logger.handlers import CallbackHandler
from turboprint_logger.processors import SecurityProcessor

box = get_container("demo")
box.globals.processors.add(SecurityProcessor())
box.globals.filters.add(LevelFilter(allowed_levels=None))
box.globals.handlers.add(
    CallbackHandler(lambda r: print("общий:", r.logger.name, dict(r.context)))
)

box.get_logger("a").info("раз", context={"password": "qwerty"})
box.get_logger("b").info("два")
```

Вывод:

```text
общий: a {'password': '******'}
общий: b {}
```

`globals.level` — дополнительный порог: запись должна пройти и его, и уровень логгера.
`globals.context`, `.tags`, `.flags` добавляются в каждую запись; при совпадении ключей
важнее значения логгера и вызова. `globals.formatter` не используется.

| Настройка                                           | Действие                       |
| --------------------------------------------------- | ------------------------------ |
| `globals.status.global_handlers`, `.global_filters` | выключают общие                |
| `globals.status.handlers`, `.filters`               | выключают **локальные** у всех |
| `globals.propagate = False`                         | не брать процессоры родителей  |

```python
from turboprint_logger import get_container
from turboprint_logger.handlers import CallbackHandler

box = get_container("demo")
box.globals.handlers.add(CallbackHandler(lambda r: print("общий", r.message)))
log = box.get_logger("a")
log.handlers.add(CallbackHandler(lambda r: print("свой", r.message)))

box.globals.status.handlers.disable()
log.info("1")
box.globals.status.handlers.enable()
box.globals.status.global_handlers.disable()
log.info("2")
```

Вывод:

```text
общий 1
свой 2
```

## Операции с контейнером

| Метод                      | Действие                                            |
| -------------------------- | --------------------------------------------------- |
| `get_logger(name, config)` | получить или создать логгер                         |
| `configure(config)`        | применить настройки ко всем логгерам                |
| `get_metrics()`            | счётчики по всем логгерам                           |
| `clone(name)`              | новый контейнер с теми же настройками, без логгеров |
| `unregister_logger(log)`   | забыть логгер                                       |
| `register_logger(log)`     | вернуть его                                         |
| `flush()`                  | дописать буферы всех обработчиков                   |
| `shutdown()`               | закрыть всё и забыть логгеры                        |

```python
from turboprint_logger import Config, Level, get_container

box = get_container("demo")
log = box.get_logger("api")

box.configure(Config(level=Level.ERROR))
print(log.level.get().name)

log.error("ошибка")
metrics = box.get_metrics()["api"]
print({level.name: n for level, n in metrics.items()})

copy = box.clone("demo_copy")
print(copy.name)

box.unregister_logger(log)
print(box.get_logger("api") is log)
box.register_logger(log)
print(box.get_logger("api") is log)

box.flush()
box.shutdown()
print(box.get_metrics())
```

Вывод:

```text
ERROR
{'ERROR': 1}
demo_copy
False
True
{}
```

`clone` использует те же объекты обработчиков. Если явно переданное имя занято,
возникает `ContainerAlreadyExistsError`; имя по умолчанию получает номер
(`demo_clone2`). `container.shutdown` закрывает также обработчики из `defaults` и
`globals`. `shutdown` отдельного логгера не закрывает обработчик, которым пользуется
кто-то ещё.
