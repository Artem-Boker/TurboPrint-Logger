# Документация TurboPrint-Logger

Документация описывает код версии **0.5.2**.

## Как читать

* **Впервые видите библиотеку?** Пройдите по порядку: установка → быстрый старт →
  словарь терминов → логгеры → уровни.
* **Ищете конкретный класс?** Откройте страницу из раздела «Компоненты».
* **Что-то работает не так?** [Известные проблемы](known-issues.md) и
  [исключения](exceptions.md).

## Как устроены примеры

Каждый блок кода на Python — **самостоятельная программа**: скопируйте его в файл
`example.py` и запустите `python example.py`. Под примером часто есть блок
«Вывод»; вместо настоящих даты и времени в нём написано `[дата время]`, а цвета
не показаны.

Один запуск — одна новая программа, поэтому настройки из одного примера не
переходят в другой.

```{toctree}
:maxdepth: 2
:caption: Начало

installation
quickstart
glossary
migration
```

```{toctree}
:maxdepth: 2
:caption: Основы

loggers
levels
context
containers
record
```

```{toctree}
:maxdepth: 2
:caption: Компоненты

handlers
formatters
filters
processors
decorators
```

```{toctree}
:maxdepth: 2
:caption: Настройка и расширение

configuration
integrations
templates/index
cli
```

```{toctree}
:maxdepth: 1
:caption: Справка

exceptions
known-issues
performance
development
changelog
```
