# Numerical calculations

[autoTQFT](../../README.md) · [Contents](../README.md) · [Reference](../REFERENCE.md)

[Build a Hamiltonian](#build-the-operator) · [Dense ED](#diagonalize-a-small-sector) · [Iterative ED](#solve-for-low-energy-states) · [DMRG](#optimize-an-mps)

## Build the operator

The following examples use the same **2 × 3 honeycomb torus** from [Testset 1](../../examples/testset-1/README.md). The physical conditions fix three hard-core bosons on twelve sites. Start `"$AUTOTQFT_PYTHON"` at the repository root with the [core environment](../INSTALL_AND_OPERATE.md#first-installation) loaded. For the final DMRG step, install [TeNPy](../INSTALL_AND_OPERATE.md#dmrg-with-tenpy) in this environment first.

```python
from pathlib import Path
import numpy as np
from autotqft.lattice import interpret, load
from autotqft.lattice.physical_conditions import resolve_charges
from autotqft.numerical.hamiltonian import Hamiltonian

case = Path("harness/benchmarks/numerical/set-1/case-102")
document = load(case / "model.json")
document["instance"]["shape"] = [2, 3]
model = interpret(document)
charges = resolve_charges(model, load(case / "physical_conditions.json"))
H = Hamiltonian(model)
action, rows = H.sector(**charges)
print(action.shape)
```

`Hamiltonian.sector` returns a linear operator and the row indices of the selected sector in the full basis. Its shape is `(220, 220)`. Keep `rows` with state vectors for later measurements. For an unrestricted input, `resolve_charges` returns `None` and the operator is `H.action()`.

## Diagonalize a small sector

Use a dense matrix only when it fits in memory along with all eigenvectors.

```python
matrix = action @ np.eye(action.shape[0], dtype=action.dtype)
np.testing.assert_allclose(matrix, matrix.conj().T, atol=1e-12)
energies, states = np.linalg.eigh(matrix)
print(action.shape, energies[:3] - energies[0])
```

The first three relative energies are approximately **0, 0.0004300 and 0.3706513**. The splitting within the lowest pair is much smaller than the gap to the third state on this torus. The [comparison across sizes](../../examples/testset-1/README.md#low-energy-spectra) shows why that observation depends on the geometry.

## Solve for low-energy states

For larger systems use the action directly. [Select a PETSc/SLEPc environment](../guides/environments/numerics.md#iterative-exact-diagonalization) matching `action.dtype` and repeat the operator setup there. The honeycomb example has complex hopping.

```python
from autotqft.numerical import ed

values, vectors, diagnostics = ed.solve(action, 3, method="lobpcg")
print(values, diagnostics["absolute_residual_norms"])
print(diagnostics["orthonormality_frobenius_error"])
```

[`ed.solve`](../../prototype/autotqft/numerical/ed.py) accepts `method="gd"` for generalized Davidson. The optional `residual_tolerance`, `max_iterations` and `initial` control the solve. Inspect how many states were returned before computing a gap. Residuals and orthogonality describe the returned vectors and cannot exclude missing states.

## Optimize an MPS

In the [TeNPy environment](../INSTALL_AND_OPERATE.md#dmrg-with-tenpy), continue from the dense calculation above. [`mpo`](../../prototype/autotqft/numerical/hamiltonian.py) builds a finite matrix product operator from the **same lattice model**. The physical torus couplings are retained in the operator even though the MPS chain has open ends. The initial occupations below select the same three-particle sector as ED.

```python
from tenpy.networks.mps import MPS
from autotqft.numerical.hamiltonian import mpo
from autotqft.numerical import mps

native = mpo(model, charges=charges["charges"], moduli=charges.get("moduli"))
initial = MPS.from_product_state(native.H_MPO.sites, [1, 0, 0, 0] * 3,
                                 bc="finite", dtype=native.H_MPO.dtype,
                                 unit_cell_width=12)
energy, psi, info = mps.solve(native, initial, options={
    "max_sweeps": 16, "mixer": True, "trunc_params": {"chi_max": 64}
})
print(energy, energies[0], abs(energy - energies[0]))
```

The ED ground-state energy is approximately **−7.1638053634**. Compare the energy returned by DMRG with this value, then vary the bond dimension or initial state. Agreement in energy tests this calculation at one size. To assess the low-energy subspace also check other states, their overlaps and their observables.

[`mps.solve`](../../prototype/autotqft/numerical/mps.py) takes an initial MPS in the MPO site order. Set positive values for `max_sweeps` and `trunc_params.chi_max`. To target a higher state, pass previously obtained states in the same charge sector as `orthogonal_to=[psi]` and check `info["reference_overlap_magnitudes"]` after the solve.

[ED operations](../../prototype/autotqft/numerical/ed-operations.md) · [MPS operations](../../prototype/autotqft/numerical/mps-operations.md) · [Measurements](measurements.md)
