# Density matrix renormalization group

[autoTQFT](../../README.md) · [Contents](../README.md) · [Lattice research](../LATTICE_MODELS.md) · [Numerical investigation](../NUMERICAL_SIMULATIONS.md)

When ED becomes too costly, `mps.solve` approximates low-energy states by matrix product states (MPS) using TeNPy’s **two-site DMRG** algorithm.

<p align="center">
  <a href="../assets/dmrg-sweep.svg"><img src="../assets/dmrg-sweep.svg" width="572" alt="The two-site update optimizes a neighbouring pair of tensors in the matrix product state and moves along the chain."></a>
</p>

## A DMRG sweep

1. **Optimize a pair of sites.** TeNPy diagonalizes small local effective Hamiltonians directly and uses Lanczos iteration for larger ones.
2. **Split the pair.** A singular value decomposition separates the optimized tensors and truncates the bond between them.
3. **Sweep along the chain.** Repeat the update on neighbouring pairs. Compare energies and observables as the number of sweeps and the bond dimension increase.

Higher states can be targeted by imposing orthogonality to previously obtained states. On small systems, ED provides an independent check of the low-energy subspace.

[DMRG and MPS operations](../../prototype/autotqft/numerical/mps-operations.md) · [DMRG source code](../../prototype/autotqft/numerical/mps.py)

## Run a six-site Heisenberg chain

Follow the [TeNPy installation](../INSTALL_AND_OPERATE.md#dmrg-with-tenpy). From the repository root with `.autotqft/env.local` loaded, run the following with the selected Python interpreter. This small open spin-½ chain uses the zero-magnetization sector.

```sh
"$AUTOTQFT_PYTHON" - <<'PYTHON'
from tenpy.models.spins import SpinChain
from tenpy.networks.mps import MPS
from autotqft.numerical import mps

model = SpinChain({"L": 6, "S": 0.5, "bc_MPS": "finite", "conserve": "Sz"})
initial = MPS.from_product_state(model.lat.mps_sites(), ["up", "down"] * 3,
                                 bc="finite", unit_cell_width=6)
options = {"max_sweeps": 10, "trunc_params": {"chi_max": 16}}
energy, state, info = mps.solve(model, initial, options=options)
print(round(energy, 9), info["mps_bonds"], info["native_sweep_stable"])
PYTHON
```

The energy is approximately **−2.493577134** in units of the exchange coupling. The other outputs give the five bond dimensions and TeNPy's sweep convergence flag. `mps.solve` takes a finite matrix product operator model and an initial state in the same site order. Set both `max_sweeps` and `chi_max` explicitly.

[**Compare ED and DMRG on the same honeycomb torus**](../reference/numerics.md#build-the-operator) shows how to construct a TeNPy model from a lattice contract, select the particle number and check the variational energy.

## Convergence and cost

The bond dimension controls how much entanglement the MPS can represent. Increasing it raises memory and computation costs. The site ordering affects which physical interactions cross a cut of the chain, so changing the cylinder circumference can substantially change the required bond dimension.

Track the energies, energy variances and observables as the calculation is refined. When targeting several nearly degenerate states, check their overlaps and whether the same low-energy space is recovered. An unresolved ordering limits what can be inferred about the gap.

[Resource estimates](../../prototype/autotqft/numerical/resource-requirements.md) · [Numerical environment](../guides/environments/numerics.md#numerical-environment-setup) · [Python API](../reference/numerics.md) · [ED](solvers.md)

## Software reference

- **TeNPy** — J. Hauschild et al.,
  [Tensor network Python (TeNPy) version 1](https://doi.org/10.21468/SciPostPhysCodeb.41),
  *SciPost Physics Codebases* **41** (2024).
