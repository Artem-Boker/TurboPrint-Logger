# Базовые классы менеджеров

Это **внутренний** API из `managers/_mixins.py`: он может измениться.

| Класс             | Возможности                                                                                              |
| ----------------- | -------------------------------------------------------------------------------------------------------- |
| `CollectionMixin` | список: `get`, `add`, `remove`, `clear`, `copy`, `len`, `in`, индекс, перебор                            |
| `ItemMixin`       | одно значение: `get`, `set`, `copy`, значение `default`                                                  |
| `MappingMixin`    | словарь: `get`, `update`, `clear`, `copy`, `keys`, `values`, `items`, `len`, `in`, `[ключ]`, перебор пар |
| `TemporaryMixin`  | временная замена: `temporary(...)`                                                                       |
| `MappingMixin`    | словарь: `get`, `update`, `clear`, `copy`, `keys`, `values`, `items`, `len`, `in`, `[key]`, перебор пар  |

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

Вывод:

```text
a True 3 ['c', 'b', 'a']
('a', 'b', 'c') True
none
temp
new
```
