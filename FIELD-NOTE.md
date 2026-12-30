# A replay or a conflicting revision?

Two files carry the same SKU and revision. One says five units remain. The other marks the item as deleted. Sorting by revision alone makes the winner depend on input order.

Run this preflight before the sample MERGE. It treats identical business payloads as retries. It holds the entire batch if any key has competing payloads, including a conflict with the target at the same revision.

## Reproduce locally

Copy this block into a Python 3.10+ shell or run it as a script. It uses synthetic data and the standard library. Keep assertions enabled.

```python
from collections import defaultdict

def conflicts(existing, incoming):
    seen = defaultdict(set)
    for sku, revision, qty, deleted in [*existing, *incoming]:
        seen[sku, revision].add((qty, deleted))
    return sorted(k for k, payloads in seen.items() if len(payloads) > 1)

stock = ("A", 8, 5, False)
deleted = ("A", 8, 0, True)
assert conflicts([], [stock, stock]) == []
assert conflicts([], [stock, deleted]) == [("A", 8)]
assert conflicts([stock], [deleted]) == [("A", 8)]
assert conflicts([stock], [("A", 9, 0, True)]) == []
print("Replay, batch conflict, target conflict and new revision checked")
```

## Interpret the result

In a large table, narrow the target read to incoming keys. Check non-null keys and revisions before grouping. Preserve the rejected input and its source identifiers. A separate preflight can race another writer, so serialize writers for this exercise.

Try renaming a file while keeping its rows unchanged. Which layer recognizes the retry? Compare the [file-level COPY INTO exercise](https://analyticliya.in/lessons/databricks-copy-retry) with the business-key test above.

Published by Analyticliya as a companion to [the original lab](TUTORIAL.md).
