# Installation

## What you need

Python **3.12 or newer**. Check the version:

```bash
python --version
```

## Install the library

Run one of these commands in a terminal:

```bash
pip install TurboPrint-Logger     # the usual way
uv add TurboPrint-Logger          # if the project is managed with uv
```

`colorama` (colors), `emoji` (level icons) and `markupsafe` (safe HTML) are
installed along with it.

## Check that it works

```python
from turboprint_logger import __version__, get_logger

print(__version__)
get_logger("app").info("Everything works")
```

Output:

```text
[date time] app | INFO: Everything works
```

## Command line (optional)

To use the [`tp`](cli.md) command you need the `cli` extra:

```bash
pip install "TurboPrint-Logger[cli]"
```

## Additional packages (optional)

Install them only when you need the corresponding feature.

| Package | What it adds | Without it |
| ------------------------------- | -------------------------------- | -------------------------------- |
| `PyYAML` | YAML configs and `YAMLFormatter` | an error when YAML is used |
| `cachetools` | `DeduplicationFilter` | `LibraryImportError` |
| `orjson`, `msgspec` or `ujson` | a faster `JSONFormatter` | the standard `json` is used |

```bash
pip install pyyaml cachetools orjson
```
