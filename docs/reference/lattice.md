# Lattice models

[autoTQFT](../../README.md) · [Contents](../README.md) · [Reference](../REFERENCE.md)

[`autotqft.lattice.load`](../../prototype/autotqft/lattice/expressions.py) reads a JSON document. [`interpret`](../../prototype/autotqft/lattice/model.py) resolves the model definition. [`resolve_charges`](../../prototype/autotqft/lattice/physical_conditions.py) evaluates physical conditions on that instance.

```python
from pathlib import Path
from autotqft.lattice import interpret, load
from autotqft.lattice.physical_conditions import resolve_charges

case = Path("harness/benchmarks/numerical/set-1/case-102")
document = load(case / "model.json")
document["instance"]["shape"] = [2, 3]
model = interpret(document)
charges = resolve_charges(model, load(case / "physical_conditions.json"))
```

For this example, the condition fixes three particles. The result can be passed to `Hamiltonian.sector`. Unrestricted inputs return `None`, in which case use the full action.

[Model and constraints](../lattice/contract.md) · [Construct the Hamiltonian](numerics.md#build-the-operator)
