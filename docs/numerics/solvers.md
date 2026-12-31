# Exact diagonalization

<a id="low-energy-states-with-ed-and-dmrg"></a>

[autoTQFT](../../README.md) · [Contents](../README.md) · [Lattice research](../LATTICE_MODELS.md) · [Numerical investigation](../NUMERICAL_SIMULATIONS.md)

The size of the Hilbert space sets the cost of exact diagonalization (ED). Conserved quantities can split the Hamiltonian into blocks. A physical constraint, such as a fixed particle number, selects which blocks belong to the problem.

<p align="center">
  <a href="../assets/ed-sectors.svg"><img src="../assets/ed-sectors.svg" width="582" alt="A block diagonal Hamiltonian and the low-energy spectrum in each of three symmetry sectors. Schematic."></a>
</p>

## Choosing a solver

For small symmetry sectors, a dense solver can compute the full spectrum. For larger sectors, `ed.solve` uses SLEPc to find low-energy states without storing the full matrix.

| Method | When to use it |
| --- | --- |
| **Dense diagonalization** | Compute the full spectrum of a small system, as in Testset 1. |
| **LOBPCG** | Find several low-energy states with the default locally optimal block preconditioned conjugate gradient method. |
| **Generalized Davidson** | When LOBPCG struggles to converge, `method="gd"` allows a larger search space at the cost of additional memory. |

For both iterative methods, autoTQFT checks the **residual of each eigenpair** and the **orthogonality of the returned states**.

[ED operations](../../prototype/autotqft/numerical/ed-operations.md) · [ED source code](../../prototype/autotqft/numerical/ed.py)

[**Build and diagonalize the honeycomb Hamiltonian**](../reference/numerics.md#build-the-operator) · [Check the same model with DMRG](../reference/numerics.md#optimize-an-mps)

## Checking the low-energy subspace

For a normalized approximate eigenvector ψ with energy expectation *E*, the residual ‖*H*ψ − *E*ψ‖ measures the error in the eigenvalue equation. If two energies are close, check that the residuals are small on the scale of the proposed splitting. Orthogonality and the number of returned states also matter when the solver targets a degenerate subspace.

To estimate the gap, merge the levels from all allowed sectors and include at least one state above the candidate ground space. See [ground-state degeneracy and gap](measurements.md).

<a id="density-matrix-renormalization-group"></a>

When memory or time limits rule out ED, [two-site DMRG](dmrg.md) is an alternative.

[Dense ED example](../../examples/testset-1/README.md) · [Python API](../reference/numerics.md) · [Numerical environment](../guides/environments/numerics.md#numerical-environment-setup)

## Software references

- **SLEPc** — V. Hernández, J. E. Román and V. Vidal,
  [SLEPc: A scalable and flexible toolkit for the solution of eigenvalue problems](https://doi.org/10.1145/1089014.1089019),
  *ACM Transactions on Mathematical Software* **31**, 351–362 (2005).
