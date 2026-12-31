# Category equivalence

[autoTQFT](../../README.md) · [Contents](../README.md) · [Reference](../REFERENCE.md)

Use the original bytes of two [verified presentations](../category/verifier.md). Both `spec@v3` files must use the same `indexing`. Choose the function for [`scalar@v1`](#scalar-presentations) or [`multiplicity@v2`](#matrix-presentations).

## Scalar presentations

For `scalar@v1` inputs with complete *N*, *F* and *R*, [`compute_complete_scalar_identity_batch`](../../prototype/autotqft/identity/complete_scalar.py) returns both the fusion and braided identities in input order.

```python
from pathlib import Path
from autotqft.identity.complete_scalar import compute_complete_scalar_identity_batch

def compare_scalar(left_path, right_path):
    left, right = compute_complete_scalar_identity_batch(
        [Path(left_path).read_bytes(), Path(right_path).read_bytes()]
    )
    return {
        "fusion_equivalent": left["fusion_semantic_parent"] == right["fusion_semantic_parent"],
        "braided_equivalent": left["semantic_subject"] == right["semantic_subject"],
    }
```

**Example — semion and anti-semion.** Make a copy of the [semion input](../../prototype/fixtures/braid_capability/a1-level-1.json). In the copy, change `root_index` in `R["1|1|0"]` from `2` to `1` to replace *i* with −*i*. [Verify both inputs](../../examples/semion/README.md) at scope `NFR`. Calling `compare_scalar` with the two file paths returns `{"fusion_equivalent": True, "braided_equivalent": False}`.

For [fusion-only inputs](../guides/equivalence.md#compare-scalar-presentations) with `R = {}`, pass `fusion_only=True` to `compute_complete_scalar_identity_batch` and compare the returned identities directly.

## Matrix presentations

For `multiplicity@v2` inputs, [`autotqft.identity.presentation_pair.compare_inputs`](../../prototype/autotqft/identity/presentation_pair.py) compares one pair at the requested scope.

```python
from pathlib import Path
from autotqft.identity.presentation_pair import compare_inputs

def compare_braidings(left_path, right_path):
    return compare_inputs(Path(left_path).read_bytes(),
                          Path(right_path).read_bytes(), braided=True)
```

| Argument | Meaning |
| --- | --- |
| `left`, `right` | Original presentation bytes |
| `braided` | Compare fusion data alone (`False`) or include braiding (`True`) |
| `seconds` | Optional allowance for the comparison |
| `supplied_witness` | Optional witness to check, including for identical inputs |

Read `scope`, `outcome` and `proof_kind` together. An unsuccessful witness or an unfinished calculation leaves open the possibility of another equivalence.

[Equivalence and changes of basis](../FUSION_CATEGORIES.md#category-equivalence) · [Comparison guide](../guides/equivalence.md)
