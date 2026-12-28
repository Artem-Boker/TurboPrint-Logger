# Командная строка

Команды выполняются в терминале. Сначала установите набор `cli`:

```bash
pip install "TurboPrint-Logger[cli]"
```

`turboprint`, `tp` и `python -m turboprint_logger` — одно и то же.

| Команда              | Что делает               |
| -------------------- | ------------------------ |
| `tp --help`          | список команд            |
| `tp version`         | версии библиотеки и CLI  |
| `tp demo levels`     | таблица уровней          |
| `tp demo processing` | порядок обработки записи |
| `tp watch`           | зависимости пакета       |
| `tp config …`        | пока не реализовано      |

`--help` есть у каждой команды.

## version

```bash
tp version
```

```text
TurboPrint-Logger
version: 0.5.2
CLI version: 0.1.0
```

## demo levels

```bash
tp demo levels               # три столбца
tp demo levels --columns 2
```

Показывает значок, имя и число каждого стандартного уровня.

## demo processing

```bash
tp demo processing
tp demo processing --update-record   # процессоры при этом меняют запись
```

```text
start global processor
start logger processor
global filter
logger filter
add metrics
global handler
logger handler
end logger processor
end global processor
```

## watch

```bash
tp watch                 # пакет и прямые зависимости
tp watch --depth 2       # на уровень глубже
tp watch --all           # также extras и необязательные пакеты
```

```text
TurboPrint-Logger 0.5.2
├── colorama 0.4.6
├── emoji 2.16.0
└── markupsafe 3.0.4
```

Версии зависят от вашей установки.

## config

Подкоманды `diff`, `doctor`, `format`, `generate`, `inspect`, `lint`, `merge`,
`migrate`, `plugins`, `show`, `tree`, `validate` пока заглушки:

```bash
tp config show
```

```text
to be continued...
```
