# Command line

The commands are run in a terminal. First install the `cli` extra:

```bash
pip install "TurboPrint-Logger[cli]"
```

`turboprint`, `tp` and `python -m turboprint_logger` are the same thing.

| Command | What it does |
| -------------------- | ------------------------------ |
| `tp --help` | list of commands |
| `tp version` | library and CLI versions |
| `tp demo levels` | table of levels |
| `tp demo processing` | the order of record processing |
| `tp watch` | package dependencies |
| `tp config …` | configuration files |

Every command has `--help`.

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
tp demo levels               # three columns
tp demo levels --columns 2
```

Shows the icon, name and number of each standard level.

## demo processing

```bash
tp demo processing
tp demo processing --update-record   # processors change the record here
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
tp watch                 # the package and direct dependencies
tp watch --depth 2       # one level deeper
tp watch --all           # also extras and optional packages
```

```text
TurboPrint-Logger 0.5.2
├── colorama 0.4.6
├── emoji 2.16.0
└── markupsafe 3.0.4
```

Versions depend on your installation.

## config

Commands for [configuration files](configuration.md) in JSON or YAML format
(YAML needs `pyyaml`).

| Command | What it does |
| ------- | ---------- |
| `generate [profile]` | create a config: `standard` (default), `dev`, `prod`, `test`, `json`, `minimal` |
| `validate FILE` | check without creating anything |
| `lint FILE` | advice; with `--strict` exit code 1 if there are remarks |
| `doctor [FILE]` | Python and package versions; for a file also a check and access to log folders |
| `show FILE` | the config after variable substitution |
| `inspect FILE LOGGER` | settings of one logger |
| `tree FILE` | logger tree |
| `diff FILE1 FILE2` | differences; exit code 1 if there are any |
| `merge FILE1 FILE2` | combine: the second extends the first |
| `format FILE` | a uniform key order |
| `migrate FILE` | carry over a `dictConfig` of the standard `logging` |
| `plugins` | available components, including plugins |

```bash
tp config generate prod --out logging.json
tp config validate logging.json          # OK
tp config tree logging.json
tp config show logging.json --to yaml
```

* `generate`, `merge` and `migrate` without `--out` print the result to the
  screen. An existing file is overwritten only with `--force`.
* `format` changes the file only with `--write`; `--to yaml` or `--to json`
  changes the format.
* `show`, `inspect` and `diff` hide secrets.
* `migrate` carries over stream and file handlers, `RotatingFileHandler` and
  `NullHandler`. Formatters, filters and the rest are not carried over — the
  command lists what was skipped.
