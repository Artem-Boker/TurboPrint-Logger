# Glossary

## The path of one message

```text
log.info("Hello")
   │
   ▼
the logger checks the level ──► creates a record (Record)
   │
   ▼
processors modify the record ──► filters decide whether it is needed
   │
   ▼
handlers ──► a formatter turns the record into a string ──► screen / file
```

## Terms

| Term | In plain words | More |
| ----------------------- | ------------------------------------------------------------ | ------------------------------------------------- |
| Logger (`Logger`) | A named “notebook” you write through | [loggers](loggers.md) |
| Level (`Level`) | Importance of a message as a number: the higher, the more important | [levels](levels.md) |
| Record (`Record`) | One message with all its details | [record](record.md) |
| Handler (`Handler`) | Where to send a record: screen, file, your function | [handlers](handlers.md) |
| Formatter (`Formatter`) | What a record looks like as a string | [formatters](formatters.md) |
| Filter (`Filter`) | Gatekeeper: lets a record through or not | [filters](filters.md) |
| Processor (`Processor`) | Editor: adds or hides data in a record | [processors](processors.md) |
| Context | Key–value data attached to a record | [context](context.md) |
| Tags | Labels for searching and filtering | [context](context.md#tags) |
| Flags | Named yes/no switches | [context](context.md#flags) |
| Manager | A part of a logger that stores one thing: `log.level`, `log.tags` | [loggers](loggers.md#logger-managers) |
| Container (`Container`) | A separate “world” of loggers with its own settings | [containers](containers.md) |
| Decorator | An `@...` line above a function that adds behavior to it | [decorators](decorators.md) |
| Traceback | Python's report of where an error happened | [formatters](formatters.md#traceback) |
