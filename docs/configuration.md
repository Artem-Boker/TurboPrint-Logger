# Конфигурация из файла

Настройки логирования можно вынести из кода в файл и менять без правки программы.
Этим занимается `ConfigManager`. JSON работает сразу, для YAML нужен `PyYAML`.

## Первый пример

```python
from pathlib import Path

from turboprint_logger import ConfigManager, get_logger

Path("logging.yaml").write_text(
    """
loggers:
  app:
    level: DEBUG
    context:
      service: api
    tags: [backend]
""",
    encoding="utf-8",
)

ConfigManager().load_file("logging.yaml")
log = get_logger("app")
log.debug("настроено из файла")
print(log.context.get(), log.tags.get())
```

Вывод:

```text
[дата время] app | DEBUG: настроено из файла
{'service': 'api'} {'backend'}
```

## Структура файла

Наверху — ключ `loggers`, под ним имена логгеров (`root` — корневой). Другие ключи
верхнего уровня игнорируются.

| Ключ логгера                        | Что писать                        |
| ----------------------------------- | --------------------------------- |
| `level`                             | имя или число уровня              |
| `formatter`                         | имя или объект с `name`           |
| `handlers`, `filters`, `processors` | список имён или объектов с `name` |
| `context`, `flags`                  | объект                            |
| `tags`                              | список                            |
| `propagate`, `status`               | `true` / `false`                  |

Для `propagate`, `status` и значений `flags` принимаются `true`/`false`, `1`/`0`,
`yes`/`no`, `on`/`off`, в том числе в кавычках. Другое значение или неизвестный ключ
логгера вызывают `ConfigSpecError`. Имена всех логгеров проверяются до изменения
настроек. `TimeFilter` принимает `start` и `end` строками (`"09:00"`), а
`ExceptionFilter` — имена исключений (`KeyError`, `модуль.Класс`). Конфиг ничего не
импортирует: модуль исключения должен быть уже загружен.

Имя компонента — это имя класса. Его параметры пишут рядом с `name` или внутри
`kwargs`:

```yaml
loggers:
  app:
    level: INFO
    handlers:
      - name: StreamHandler
        level: WARNING
        formatter: { name: PlainFormatter }
      - name: RotatingFileHandler
        kwargs:
          file_path: logs/app.log
          max_bytes: 1000000
          backup_count: 3
          filters:
            - { name: LevelFilter, min_level: ERROR }
    processors: [SecurityProcessor]
```

Уровни (`level`, `min_level`, `max_level`, `allowed_levels`), вложенные `formatter` и
`filters` преобразуются из текста автоматически. То, что нельзя записать текстом
(функции, потоки), из файла не задать: например `CallbackHandler` и `RoutedHandler`.

## Методы ConfigManager

`ConfigManager(container=None)` настраивает указанный контейнер (или `default`).

| Метод                                       | Действие                         |
| ------------------------------------------- | -------------------------------- |
| `parse_file(path)`                          | прочитать файл и вернуть словарь |
| `load_file(path, merge=False)`              | прочитать и применить            |
| `apply(config, merge=False)`                | применить готовый словарь        |
| `apply_logger(logger, config, merge=False)` | настроить один логгер            |
| `register_parser(расширение, функция)`      | добавить формат файла            |

Без `merge=True` новый список `handlers` заменяет старый. Заменённые обработчики
закрываются, если ими не пользуются другие логгеры, `globals` или `defaults` этого
контейнера.

```python
from pathlib import Path

from turboprint_logger import ConfigManager, get_container

box = get_container("demo")
manager = ConfigManager(box)
Path("c.json").write_text('{"loggers": {"app": {"tags": ["a"]}}}', encoding="utf-8")

print(manager.parse_file("c.json"))          # только прочитать
manager.load_file("c.json")                  # прочитать и применить
log = box.get_logger("app")
print(log.tags.get())

manager.apply({"loggers": {"app": {"tags": ["b"]}}}, merge=True)   # дополнить
print(sorted(log.tags.get()))
manager.apply_logger(log, {"tags": ["c"]})                        # заменить
print(log.tags.get())
```

Вывод:

```text
{'loggers': {'app': {'tags': ['a']}}}
{'a'}
['a', 'b']
{'c'}
```

Свой формат — например, TOML:

```python
import tomllib
from pathlib import Path

from turboprint_logger import ConfigManager, get_logger

Path("log.toml").write_text('[loggers.app]\nlevel = "ERROR"\n', encoding="utf-8")

manager = ConfigManager()
manager.register_parser("toml", tomllib.loads)
manager.load_file("log.toml")
print(get_logger("app").level.get().name)
```

Вывод:

```text
ERROR
```

## Переменные окружения

`parse_file` и `load_file` заменяют `${ИМЯ}` и `${ИМЯ:значение_по_умолчанию}` на
значения переменных окружения. Строка из одной подстановки превращается в число или
`true/false`, если похожа на них. `apply(dict)` ничего не подставляет.

```python
import os
from pathlib import Path

from turboprint_logger import ConfigManager

os.environ["APP_PORT"] = "8000"
Path("e.json").write_text(
    '{"port": "${APP_PORT}", "debug": "${APP_DEBUG:false}", "url": "host:${APP_PORT}"}',
    encoding="utf-8",
)
print(ConfigManager().parse_file("e.json"))
```

Вывод:

```text
{'port': 8000, 'debug': False, 'url': 'host:8000'}
```

> Подстановка действует и на шаблоны форматтеров: `${message}` в файле будет принято
> за переменную окружения, экранирования нет. Свой шаблон задавайте из кода или
> через `apply(dict)`:

```python
from turboprint_logger import ConfigManager, get_logger

ConfigManager().apply(
    {
        "loggers": {
            "app": {
                "handlers": [
                    {
                        "name": "StreamHandler",
                        "formatter": {"name": "SimpleFormatter", "template": ">> ${message}"},
                    }
                ]
            }
        }
    }
)
get_logger("app").info("шаблон из словаря")
```

Вывод:

```text
>> шаблон из словаря
```

## Ошибки

`ConfigParserError` — файл не удалось прочитать, `ConfigSpecError` — в нём неверное
описание.

```python
from turboprint_logger import ConfigManager
from turboprint_logger.exceptions.config import ConfigParserError, ConfigSpecError

manager = ConfigManager()
try:
    manager.load_file("нет.yaml")
except ConfigParserError as exc:
    print(type(exc).__name__)
try:
    manager.apply({"loggers": {"app": {"level": "LOUD"}}})
except ConfigSpecError as exc:
    print(type(exc).__name__)
```

Вывод:

```text
ConfigParserError
ConfigSpecError
```

## Что важно помнить

- Без `merge=True` перечисленные списки заменяются; не упомянутые ключи не меняются.
- Заменённые обработчики **не закрываются** (в отличие от `Logger.configure`).
- Сначала создаются все компоненты, потом меняются логгеры: ошибка в описании ничего
  не изменит. Исключение — неверное имя логгера: предыдущие уже будут настроены.
- Файл — в UTF-8, не больше 10 МБ.
- Автоматического перечитывания файла нет.
