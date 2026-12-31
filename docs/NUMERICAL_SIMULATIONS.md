# Numerical investigation

<a id="numerical-simulations"></a>

[autoTQFT](../README.md) · [Contents](README.md) · [Lattice research](LATTICE_MODELS.md)

The numerical agent investigates the low-energy properties of a [lattice Hamiltonian](lattice/contract.md). It receives the model, its physical constraints and a question, without the proposed phase or its predictions. The agent selects the calculations and interprets the results independently.

[Agent design](#agent-design) · [Numerical methods](#numerical-methods) · [Topological signatures](#topological-signatures) · [Benchmarks](#numerical-agent-benchmarks)

## Agent design

The agent typically begins with a small system and checks whether the low-energy states are well resolved. It can change the size, geometry or numerical method as it learns which physical questions remain open. An inconclusive measurement can motivate a different calculation or be reported with its limitations.

<p align="center">
  <a href="assets/numerical-workflow.png"><img src="assets/numerical-workflow.png" width="735" alt="Selection and refinement of numerical calculations, followed by checks of degeneracy, local indistinguishability and modular data."></a>
</p>

Two nearly degenerate states might be the ground states of a topological phase or the two orientations of an ordered magnet. A local observable can distinguish the latter even when both energy eigenstates have zero magnetization. If local measurements leave the question open, the agent can turn to the more demanding extraction of modular data.

The numerical assessment records the observations, their interpretation and uncertainties. In a model search, a [comparison agent](lattice/search.md#comparison-and-feedback) then relates the assessment to the target and alternative theories.

<a id="calculations"></a>

### Starting a study

The `research-files` program gives the agent a workspace with the Hamiltonian, physical conditions and question. The agent writes and runs calculations using [`autotqft.numerical`](../prototype/autotqft/numerical/README.md). The same functions can be called directly from Python.

[Prepare a local study](agents/running.md#study-a-hamiltonian) · [Load a model and resolve its constraints](reference/lattice.md) · [Build the Hamiltonian](reference/numerics.md#build-the-operator)

## Numerical methods

- [**Exact diagonalization (ED)**](numerics/solvers.md) — Obtain a complete small spectrum or solve for a few low-energy states by iteration. `Hamiltonian.sector` selects a charge sector and `ed.solve` calls SLEPc for iterative calculations.
- [**Density matrix renormalization group (DMRG)**](numerics/dmrg.md) — Approximate low-energy states with matrix product states when ED becomes too costly. `mps.solve` runs two-site DMRG with TeNPy.

**Try both methods on the same system.** The [honeycomb example](reference/numerics.md#build-the-operator) fixes three particles on twelve sites. It constructs the Hamiltonian once, diagonalizes the 220-dimensional sector and compares the ground-state energy with a variational MPS calculation.

## Topological signatures

On a lattice with periodic boundary conditions in two independent directions, a path can wind around either cycle of a **torus**. The ground states can carry different topological labels even when they agree on every local measurement.

<p align="center">
  <a href="assets/torus.png"><img src="assets/torus.png" width="246" alt="The two cycles u and v on a torus with periodic boundary conditions."></a>
</p>

The agent first looks for a low-energy subspace and tests whether conventional symmetry breaking accounts for its degeneracy. The overlaps of minimally entangled states for different cuts of the torus can then reveal the statistics of the anyons.

| Observable | Question |
| --- | --- |
| [Ground-state degeneracy and gap](numerics/measurements.md) | Is a group of low-lying states separated from higher excitations? |
| [Local indistinguishability](numerics/local-observables.md) | Can local observables distinguish the states or reveal symmetry breaking? |
| [Modular data](numerics/modular-data.md) | What do minimally entangled states on the torus reveal about anyon statistics? |
| [Topological entanglement entropy](numerics/entropy.md) | Does a disk entropy estimate support the other signatures? |

<a id="a-first-calculation"></a>

[**Try all six Testset 1 models**](../examples/testset-1/README.md) · [Numerical API](reference/numerics.md) · [Measurement API](reference/measurements.md)

## Numerical agent benchmarks

How well does this procedure work when the target is withheld? Compare the [model catalogue and previously reported diagnostics](numerics/benchmarks.md) with the [agent’s results](numerics/benchmark-results.md). For one checkerboard model the modular matrix is close to the prediction even though the splitting exceeds the gap. The spectrum and matrix provide different information about the candidate subspace.
