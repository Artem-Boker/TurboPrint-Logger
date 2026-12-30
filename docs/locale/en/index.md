# TurboPrint-Logger documentation

This documentation describes the code of version **0.5.2**.

## How to read it

* **New to the library?** Go in order: installation → quick start →
  glossary → loggers → levels.
* **Looking for a specific class?** Open a page from the “Components” section.
* **Something not working as expected?** See [known issues](known-issues.md) and
  [exceptions](exceptions.md).

## How the examples work

Every Python code block is a **self-contained program**: copy it into a file
`example.py` and run `python example.py`. An example is often followed by an
“Output” block; `[date time]` stands for the real date and time there, and colors
are not shown.

One run is one new program, so settings from one example do not carry over to
another.

```{toctree}
:maxdepth: 2
:caption: Getting started

installation
quickstart
glossary
migration
```

```{toctree}
:maxdepth: 2
:caption: Basics

loggers
levels
context
containers
record
```

```{toctree}
:maxdepth: 2
:caption: Components

handlers
formatters
filters
processors
decorators
```

```{toctree}
:maxdepth: 2
:caption: Configuration and extension

configuration
integrations
templates/index
cli
```

```{toctree}
:maxdepth: 1
:caption: Reference

exceptions
known-issues
development
changelog
```
