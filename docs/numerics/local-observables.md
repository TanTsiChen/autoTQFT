# Local indistinguishability

[autoTQFT](../../README.md) · [Contents](../README.md) · [Lattice research](../LATTICE_MODELS.md) · [Numerical investigation](../NUMERICAL_SIMULATIONS.md)

A defining feature of topological degeneracy is that local measurements cannot distinguish the ground states in the thermodynamic limit. A finite-size calculation can test particular operators and regions.

<p align="center">
  <a href="../assets/local-probes.png"><img src="../assets/local-probes.png" width="498" alt="Left, matrix elements of O at one site in the low-energy basis. Right, correlations between sites i and j at increasing separation."></a>
</p>

## A local observable in the low-energy space

For a candidate ground-state subspace spanned by *q* orthonormal low-energy states |ψₘ⟩, evaluate the matrix of a local Hermitian observable *O* in this basis.

<p align="center">(<i>O</i><sub>low</sub>)<sub>mn</sub> = ⟨ψₘ|<i>O</i>|ψₙ⟩</p>

Local indistinguishability requires this matrix to approach a scalar multiple of the identity in the thermodynamic limit. The largest difference in the expectation value of *O* between **any two normalized superpositions** in this subspace is

<p align="center">δ<sub>O</sub> = λ<sub>max</sub>(<i>O</i><sub>low</sub>) − λ<sub>min</sub>(<i>O</i><sub>low</sub>).</p>

Use the eigenvalues of the full matrix. An order parameter can vanish in each symmetry eigenstate while distinguishing their superpositions. The operator and Frobenius norms of the traceless part of this matrix also vanish when it is proportional to the identity. Their finite-size values can differ from δ<sub>O</sub>.

<p align="center">
  <a href="../assets/local-spin.svg"><img src="../assets/local-spin.svg" width="648" alt="The expectation range of one Pauli Z in Testset 1 is zero for the toric code and approximately minus to plus 0.9921 for the Ising ferromagnet."></a>
</p>

The [Testset 1 example](../../examples/testset-1/README.md#local-spin-measurements) projects a single spin operator onto the four toric code ground states or the two lowest states of the Ising ferromagnet. For the Ising pair, spin-flip symmetry makes the expectation of *Z* vanish in both parity eigenstates. The off-diagonal element connects the two states. Diagonalizing *Z* within the pair gives superpositions with opposite local magnetizations of about ±0.9921. In the toric code the projected *Z* vanishes throughout the ground space. This tests one local operator on these finite lattices.

[Calculate the expectation range in Python](../reference/measurements.md#local-observables) · [Run the local spin example](../../examples/testset-1/run.py)

A complementary check compares two reduced density matrices ρ<sub>A,m</sub> and ρ<sub>A,n</sub>, obtained by tracing out the complement of the same small region *A* in |ψₘ⟩ and |ψₙ⟩. Their trace distance ½‖ρ<sub>A,m</sub> − ρ<sub>A,n</sub>‖₁ bounds the difference in outcome probabilities for any measurement on *A*. Comparing a single pair tests only those two states.

## Symmetry breaking

The right-hand diagram shows a **two-point function** ⟨*O*ᵢ*O*ⱼ⟩. Choose candidate order parameters according to the symmetries of the Hamiltonian. For an Ising ferromagnet, for example, the one-point magnetization can vanish in a finite-system symmetry eigenstate while the spin correlations remain large at long distances.

The agent examines the dependence on distance and system size together with the corresponding structure factors and δ<sub>O</sub>. It compares the proposed symmetry-breaking pattern with the number and symmetry labels of the low-energy states. If symmetry breaking accounts for the full degeneracy, this degeneracy provides no evidence for topological order. Otherwise, the agent tests whether a locally indistinguishable subspace remains, within a single symmetry-broken sector if necessary.

[ED observables](../../prototype/autotqft/numerical/ed-operations.md#local-observable-arithmetic) · [MPS correlations](../../prototype/autotqft/numerical/mps-operations.md#local-operators-and-correlations) · [Modular data](modular-data.md)
