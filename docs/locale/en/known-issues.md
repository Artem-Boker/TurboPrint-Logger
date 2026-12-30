# Known issues

Checked against the code of version **0.5.2**.

## Open issues

There are no open issues at the moment; behavior peculiarities are listed under
“Limitations”.

## Limitations

| Peculiarity | What to do |
| --------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| `${...}` in a configuration file is treated as an environment variable | write literal text as `$${...}` |
| `install_adapter` only counts messages | [your own bridge](integrations.md#real-message-forwarding) |
| `context` and `flags` are not visible in ordinary new threads | wrap the function: `Thread(target=in_current_context(func))` |
| `globals.formatter` is not used | set the formatter on a handler or a logger |
| Changes inside `temporary` are lost on leaving the block | change the value outside the block |
| `add_note()` after the first formatting is not visible in the record's traceback | add notes before calling the logger |
| `SecurityProcessor` does not recognize every notation of secrets in text | pass secrets through `context` |
