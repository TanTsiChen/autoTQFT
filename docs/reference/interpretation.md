# TQFT interpretation

[autoTQFT](../../README.md) · [Contents](../README.md) · [Reference](../REFERENCE.md)

## Given a verified category

[`autotqft.evidence.tqft.qualify`](../../prototype/autotqft/evidence/tqft.py) reads the original proof directory and checks additional mathematical and physical structure. Use a complete `NFR` proof to classify the supplied braiding.

```python
from autotqft.evidence import tqft

def physical_result(proof_dir):
    report = tqft.qualify(proof_dir)
    decision = report["physical"]
    if decision["status"] == "interpreted":
        return decision, report["interpretations"][decision["branch"]]
    return decision, None
```

The optional `properties` argument accepts a checked property record for the same presentation. `seconds` limits the extra calculation and `progress` receives updates. The individual mathematical branches can hold useful results even when the [direct interpretation](../category/interpreter.md#read-the-decision) is unresolved.

## Given a spin extension

`qualify_spin(retained_root, extension_root, *, fermion, embedding, …)` requires proofs for both the parent and the selected extension. Specify the fermion in the extension and the embedding of the parent labels. The resulting torus calculation refers to that choice.

[Spin-sector inputs and outputs](../guides/interpretation.md#spin-sectors-for-a-selected-extension) · [Semion example](../../examples/semion/README.md)
