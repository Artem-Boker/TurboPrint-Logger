# TurboPrint-Logger

[![Документация](https://readthedocs.org/projects/turboprint-logger/badge/?version=latest)](https://turboprint-logger.readthedocs.io/ru/latest/)

Библиотека для **логирования** в Python. Лог — это дневник программы: что она
делала, когда и что пошло не так. Вместо `print()` вы пишете `log.info()`, а
библиотека сама добавляет время, важность сообщения, цвет и отправляет его на
экран или в файл.

- Версия **0.4.1**, Python **3.12+**, лицензия MIT
- Репозиторий: <https://github.com/Artem-Boker/TurboPrint-Logger>

## Установка

```bash
pip install TurboPrint-Logger
```

## Первая программа

```python
from turboprint_logger import get_logger

log = get_logger("app")          # получаем «записную книжку» с именем app
log.info("Программа запущена")   # обычное сообщение
log.error("Не найден файл")      # сообщение об ошибке
```

Вывод:

```text
[дата время] app | INFO: Программа запущена
[дата время] app | ERROR: Не найден файл
```

## Что умеет библиотека

| Задача                           | Чем решается             | Где читать                                                                            |
| -------------------------------- | ------------------------ | ------------------------------------------------------------------------------------- |
| Разделить сообщения по важности  | 19 уровней и свои уровни | [Уровни](https://turboprint-logger.readthedocs.io/ru/latest/levels.html)              |
| Писать в консоль и файлы         | обработчики              | [Обработчики](https://turboprint-logger.readthedocs.io/ru/latest/handlers.html)       |
| Менять вид строки                | форматтеры               | [Форматтеры](https://turboprint-logger.readthedocs.io/ru/latest/formatters.html)      |
| Отсеивать лишнее                 | фильтры                  | [Фильтры](https://turboprint-logger.readthedocs.io/ru/latest/filters.html)            |
| Дописывать и прятать данные      | процессоры               | [Процессоры](https://turboprint-logger.readthedocs.io/ru/latest/processors.html)      |
| Логировать функции одной строкой | декораторы               | [Декораторы](https://turboprint-logger.readthedocs.io/ru/latest/decorators.html)      |
| Настраивать из JSON и YAML       | `ConfigManager`          | [Конфигурация](https://turboprint-logger.readthedocs.io/ru/latest/configuration.html) |

## С чего начать

1. [Установка](https://turboprint-logger.readthedocs.io/ru/latest/installation.html)
2. [Быстрый старт](https://turboprint-logger.readthedocs.io/ru/latest/quickstart.html)
3. [Словарь терминов](https://turboprint-logger.readthedocs.io/ru/latest/glossary.html), если какое-то слово незнакомо

Полное оглавление — [на Read the Docs](https://turboprint-logger.readthedocs.io/ru/latest/index.html). Перед использованием в рабочем
проекте прочитайте [известные проблемы](https://turboprint-logger.readthedocs.io/ru/latest/known-issues.html).
