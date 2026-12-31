# Ground-state degeneracy and gap

<a id="interpreting-low-energy-states"></a>

[autoTQFT](../../README.md) · [Contents](../README.md) · [Lattice research](../LATTICE_MODELS.md) · [Numerical investigation](../NUMERICAL_SIMULATIONS.md)

## Ground states on a torus

A fundamental feature of topological phases of matter is that the [ground-state degeneracy can depend on the topology of the spatial manifold](https://doi.org/10.1103/PhysRevB.40.7387). The torus has two independent cycles, *u* and *v*. In a bosonic modular theory, each anyon type *a* labels a ground state |*a*⟩ in a basis associated with these cycles.

<p align="center">
  <a href="../assets/torus-states.png"><img src="../assets/torus-states.png" width="590" alt="Left, an anyon world line C along the core of a solid torus. Right, a pair is created, one anyon winds around v and the pair fuses back to the vacuum."></a>
</p>

The surface of the solid torus on the left is the spatial torus. The radial coordinate of its disk plays the role of Euclidean time *t*<sub>E</sub>. With no world lines inserted, the path integral prepares the reference state |1⟩. Inserting a world line of type *a* along the core *C* prepares |*a*⟩.

The process on the right gives the physical meaning of this insertion. Starting from |1⟩, create an anyon and its antiparticle, wind the anyon once around *v* and fuse the pair back to the vacuum. Their world lines form a non-contractible loop that can be continuously deformed into *C*.

For a fermionic system, specify the spin boundary conditions along **both** cycles and which fermion parities are included in the spectrum. Compare a parity-resolved prediction with states of that parity. A total count requires the corresponding coverage across parities.

## Low-energy spectrum

At a fixed size and geometry, order the energies across all symmetry sectors allowed by the physical constraints. For a candidate group of *q* states with energies *E*₀ through *E*<sub>q−1</sub>, compare two energy scales.

- **Splitting** *w* = *E*<sub>q−1</sub> − *E*₀ measures how far apart the lowest *q* levels are.
- **Gap** Δ = *E*<sub>q</sub> − *E*<sub>q−1</sub> measures the separation from the next state.

<p align="center">
  <a href="../assets/splitting-gap.svg"><img src="../assets/splitting-gap.svg" width="543" alt="For a candidate ground-state pair, w is the splitting E1 minus E0 and the gap is E2 minus E1."></a>
</p>

In the [honeycomb ED example](../reference/numerics.md#diagonalize-a-small-sector), the first three relative energies on a 2 × 3 torus are 0, 0.0004300 and 0.3706513. For *q* = 2 this gives *w* ≈ 0.0004300 and Δ ≈ 0.3702213.

The solver provides the levels and accuracy diagnostics. The agent assesses whether *w* is small compared with Δ, how well each scale is resolved, and whether another choice of *q* is plausible. If the next state was never computed, this spectrum gives no direct estimate of Δ. If a calculation covers only one symmetry sector, it can miss a lower excitation in another sector.

## Comparing finite systems

The agent tracks the candidate degeneracy and gap as the system grows. For a gapped phase with topological degeneracy on a torus, the splitting should vanish while the gap remains finite. Results can depend on the shape, boundary conditions and accessible sizes. The agent can request a larger calculation if it would help resolve an ambiguity.

## Local observables

A low-lying pair can also arise from symmetry breaking. The [local indistinguishability test](local-observables.md) examines how local measurements act on the entire subspace.

[Compare the toric code and Ising spectra](../../examples/testset-1/README.md#low-energy-spectra) · [ED](solvers.md) · [DMRG](dmrg.md)
