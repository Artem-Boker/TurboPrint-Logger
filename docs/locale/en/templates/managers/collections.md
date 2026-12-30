# List managers

`HandlersManager`, `FiltersManager`, `ProcessorsManager`, `TagsManager`.

| Method | Result |
| ----- | --------- |
| `add(*items)` | add |
| `get()` | a tuple; a set for tags |
| `remove(item)` | `True` if the item was there |
| `clear()` | clear |
| `copy()` | an independent copy of the list |
| `temporary(*items, replace=True)` | replace (or extend) for the duration of a block |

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

Output:

```text
['a', 'b'] True {'b'}
1 1
() ()
```
