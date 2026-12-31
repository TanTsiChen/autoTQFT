# Category equivalence

[autoTQFT](../../README.md) · [Contents](../README.md) · [Reference](../REFERENCE.md)

[`autotqft.identity.presentation_pair.compare_inputs`](../../prototype/autotqft/identity/presentation_pair.py) compares exact presentation data on the assumption that the input categories have been verified.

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

[Equivalence and changes of basis](../FUSION_CATEGORIES.md#category-equivalence) · [Scalar and matrix commands](../guides/equivalence.md)
