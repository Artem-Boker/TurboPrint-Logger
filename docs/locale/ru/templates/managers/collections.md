# Менеджеры-списки

`HandlersManager`, `FiltersManager`, `ProcessorsManager`, `TagsManager`.

| Метод | Результат |
| ----- | --------- |
| `add(*items)` | добавить |
| `get()` | кортеж; у тегов — множество |
| `remove(item)` | `True`, если элемент был |
| `clear()` | очистить |
| `copy()` | независимая копия списка |
| `temporary(*items, replace=True)` | заменить (или дополнить) на время блока |

```python
from turboprint_logger.filters import TagFilter
from turboprint_logger.managers import (
    FiltersManager,
    HandlersManager,
    ProcessorsManager,
    TagsManager,
)

tags = TagsManager("a", "b")
print(sorted(tags.get()), tags.remove("a"), tags.get())

filters = FiltersManager(TagFilter())
print(len(filters), len(filters.copy()))
print(HandlersManager().get(), ProcessorsManager().get())
```

Вывод:

```text
['a', 'b'] True {'b'}
1 1
() ()
```
