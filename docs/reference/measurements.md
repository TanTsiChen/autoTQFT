# Observables and measurements

[autoTQFT](../../README.md) · [Contents](../README.md) · [Reference](../REFERENCE.md)

## Local observables

For an orthonormal matrix of state columns `states` and an observable `operator` acting in the same basis, the extreme eigenvalues of the projected Hermitian operator give the range of its expectation value.

```python
import numpy as np

def expectation_range(states, operator):
    projected = states.conj().T @ (operator @ states)
    return np.linalg.eigvalsh(projected)[[0, -1]]
```

[Local spin in Testset 1](../../examples/testset-1/README.md#local-spin-measurements) · [Local operators on MPS](../../prototype/autotqft/numerical/mps-operations.md#local-operators-and-correlations)

## Minimally entangled states

[`mes.minimize_entropy`](../../prototype/autotqft/numerical/mes.py) searches normalized superpositions in the supplied span. Specify the sites of a region on the torus. The default `n=2` uses the second Rényi entropy.

```python
from autotqft.numerical import mes, modular

def search_cut(states, basis, sites):
    return mes.minimize_entropy(states, basis, region=sites,
                                starts=32, seed=0)
```

For a restricted basis, check the `indices` argument. The [MPS implementation](../../prototype/autotqft/numerical/mps_mes.py) operates on matrix product states.

## Three-cut overlaps

[`modular.s_from_three_cuts`](../../prototype/autotqft/numerical/modular.py) takes the three complex overlap matrices. For ordered MES bases `a`, `b` and `c` expressed as columns in the same space, the call is

```python
def estimate_s(a, b, c):
    result = modular.s_from_three_cuts(
        b.conj().T @ a, b.conj().T @ c, c.conj().T @ a
    )
    return result["S"]
```

The estimate depends on [cut orientations and basis conventions](../numerics/modular-data.md). The [worked calculation](../../examples/testset-1/run.py) constructs all three bases for the toric code.

## Entropy of a disk

Choose three adjacent, disjoint sets of site indices `A`, `B` and `C` forming a contractible disk. The [Kitaev–Preskill construction](../numerics/entropy.md) uses the same state for every region. For ED, pass the state columns and the `rows` of the [physical sector](numerics.md#build-the-operator). For a full basis omit `rows`.

```python
from autotqft.numerical import entanglement, vectors

def disk_entropy(states, basis, regions, rows=None):
    def entropy(sites):
        result = vectors.entropy(states, basis, indices=rows, region=sites)
        return [item["entropy_nats"] for item in result["states"]]
    return entanglement.entropy_subtraction(entropy, regions=regions)
```

For example, `disk_entropy(states[:, :1], H.basis, [A, B, C], rows)` evaluates one state. The result contains the seven `terms` and `gamma_finite_nats` for each input column. Validate the region geometry independently. A small torus can be too narrow to fit a suitable disk.

[Entropy and region definitions](../../prototype/autotqft/numerical/entanglement.md) · [Topological entanglement entropy](../numerics/entropy.md)
