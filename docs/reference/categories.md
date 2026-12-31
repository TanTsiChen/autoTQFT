# Category construction and verification

[autoTQFT](../../README.md) · [Contents](../README.md) · [Reference](../REFERENCE.md)

## Construct a product

[`autotqft.completion.deligne`](../../prototype/autotqft/completion/deligne.py) provides `product_spec(left, right, *, simple_pairs=None, braided=True)`. Supply two complete specifications. The function constructs the product data, optionally for a full tensor subcategory specified by the selected pairs. The result still requires verification.

[Construction methods](../guides/constructions.md) · [Category search](../category/construction.md)

## Verify a presentation

[`autotqft.verification.category.verify`](../../prototype/autotqft/verification/category.py) takes the original JSON bytes and an explicit `braided` flag. Use the [theory environment](../guides/environments.md#theory-environment-setup).

```python
from pathlib import Path
from autotqft.verification.category import verify

path = Path("prototype/fixtures/braid_capability/a1-level-1.json")
check = verify(path.read_bytes(), braided=True)
print(check.scope, check.outcome)
```

The result is a `CategoryCheck`. This input gives `NFR PROVED`. Inspect `check.checks` for individual stages. The optional `fusion_input` selects a conditional check of *R* on the specified *N*, *F*. Use a complete `NFR` check to verify all three together.

## Reopen a saved proof

[`autotqft.evidence.category.read`](../../prototype/autotqft/evidence/category.py) takes a proof directory. For instance, after running the [semion commands](../../examples/semion/README.md), pass the directory named `category` under the example workspace.

```python
from autotqft.evidence import category

def read_presentation(proof_dir):
    record = category.read(proof_dir, include_construction=False)
    return record["complete_spec_raw"]
```

The returned bytes are the complete presentation associated with this record. By default the reader also inspects available construction information.

[Save a verification result](../guides/categories.md#verify-a-complete-presentation) · [TQFT interpretation](interpretation.md)
