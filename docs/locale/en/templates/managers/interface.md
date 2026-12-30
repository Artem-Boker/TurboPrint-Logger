# Manager base classes

This is the **internal** API from `managers/_mixins.py`: it may change.

| Class             | Capabilities                                                                                                     |
| ----------------- | ---------------------------------------------------------------------------------------------------------------- |
| `CollectionMixin` | a list: `get`, `add`, `remove`, `clear`, `copy`, `len`, `in`, index, iteration                                   |
| `ItemMixin`       | a single value: `get`, `set`, `copy`, the `default` value                                                        |
| `MappingMixin`    | mapping: `get`, `update`, `clear`, `copy`, `keys`, `values`, `items`, `len`, `in`, `[key]`, iteration over pairs |
| `TemporaryMixin`  | temporary replacement: `temporary(...)`                                                                          |
| `MappingMixin`    | mapping: `get`, `update`, `clear`, `copy`, `keys`, `values`, `items`, `len`, `in`, `[key]`, iteration over pairs |

```python
from turboprint_logger.managers._mixins import (
    CollectionMixin,
    ItemMixin,
    TemporaryMixin,
)


class Targets(CollectionMixin):
    pass


class Alias(ItemMixin):
    default = "none"


targets = Targets("a")
targets.add("b", "c")
print(targets[0], "b" in targets, len(targets), list(reversed(targets)))
print(targets.copy().get(), isinstance(targets, TemporaryMixin))

alias = Alias()
print(alias.get())
with alias.temporary("temp"):
    print(alias.get())
alias.set("new")
print(alias.copy().get())
```

Output:

```text
a True 3 ['c', 'b', 'a']
('a', 'b', 'c') True
none
temp
new
```
