# Переход со стандартного `logging`

## Соответствия

| `logging` | TurboPrint |
| --------- | ---------- |
| `getLogger(name)` | `get_logger(name)` |
| `setLevel(...)` | `log.level.set(Level.X)` |
| `extra={...}` | `context={...}` |
| `exc_info=True` | `exception_info=sys.exc_info()` или `log.exception()` |
| `addHandler(h)` | `log.handlers.add(h)` |
| `addFilter(f)` | `log.filters.add(f)` |
| `Formatter(fmt)` | `SimpleFormatter(template)` |
| `disabled = True` | `log.status.logger.disable()` |
| `basicConfig` | `Config`, контейнер или файл конфигурации |

## Было и стало

```python
import logging

from turboprint_logger import Level, get_logger

# было
logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(message)s")
old = logging.getLogger("app")
old.debug("порт %s", 8000)

# стало
log = get_logger("app")
log.level.set(Level.DEBUG)
log.debug(f"порт {8000}")
```

Вывод:

```text
[дата время] app | DEBUG: порт 8000
```

## Отличия, о которых стоит помнить

- Числа уровней другие: `DEBUG=30`, `INFO=50`, `WARNING=110`, `ERROR=130`,
  `CRITICAL=150`.
- Обработчики родителей **не вызываются**; по цепочке идут процессоры и фильтры.
- Подстановки `%s` нет — используйте f-строки.
- Время в записях — UTC.
- Готовой пересылки из `logging` нет, см. [интеграции](integrations.md).

## Между версиями

Исправления в 0.4.1 изменили поведение:

- временное значение `temporary` не видно другим потокам;
- неизвестный ключ логгера в конфигурации — ошибка `ConfigSpecError`;
- `clone` с занятым именем — ошибка, а не возврат существующего объекта;
- `Config(handlers=[])` (а также `filters=[]`, `processors=[]`) означает пустой список;
- `globals.level`, `context`, `tags`, `flags` теперь действуют.


В 0.3.1 `LevelRegistry` переименован в `LevelType`. Остальное — в
[истории изменений](changelog.md).
