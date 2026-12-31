# TQFT interpreter

[autoTQFT](../../README.md) · [Contents](../README.md) · [Category research](../FUSION_CATEGORIES.md)

The interpreter asks whether the **given braiding** describes the bulk anyons of a unitary bosonic or fermionic topological order in two spatial dimensions. It starts from a [verified category](verifier.md). Its decision and predictions follow from exact calculations.

[Call `tqft.qualify`](../reference/interpretation.md#given-a-verified-category) · [Try the semion example](../../examples/semion/README.md)

## Identify the bulk anyon theory

A direct physical interpretation requires compatible unitarity and a positive ribbon structure. A simple object is **transparent** if its double exchange with every simple object is trivial.

<p align="center">
  <a href="../assets/mutual-braiding.png"><img src="../assets/mutual-braiding.png" width="336" alt="Winding an anyon around a bulk excitation amounts to two consecutive exchanges."></a>
</p>

[Mutual braiding and local excitations](anyon-theory.md#mutual-braiding-and-local-excitations) explains why the transparent simple objects distinguish the two cases.

| Transparent sector | Direct interpretation |
| --- | --- |
| Vacuum only | Bosonic order described by a unitary modular tensor category |
| Vacuum and a local fermion, with the structure of sVec | Fermionic order described by a unitary super-modular category |

The local fermion squares to the vacuum and has twist −1. A different braiding or a Drinfeld centre defines a separate question.

## Read the decision

In the [qualification report](../reference/interpretation.md), `physical.status` distinguishes four outcomes.

- `interpreted` — The report identifies the physical type and the corresponding mathematical branch.
- `inapplicable` — A proved obstruction excludes this direct unitary interpretation.
- `unsupported` — The input lacks the required braiding data.
- `unresolved` — A required calculation or proof is incomplete.

The mathematical conclusions remain available independently. For example, nonunitary modular data can be well defined. A failed attempt to find a positive metric alone leaves unitarizability open.

## Relate the data to observables

The modular *S* transformation exchanges the [cycles of a torus](../numerics/measurements.md#ground-states-on-a-torus) and reverses one orientation. In the basis labelled by anyon type, its matrix encodes mutual braiding. Its entries can be represented by a [Hopf link](../assets/hopf-link.svg) of two closed anyon world lines. In a lattice calculation, [overlaps between ground-state bases](../numerics/modular-data.md) for different cuts of a torus can give an estimate of *S*.

<p align="center">
  <a href="../assets/modular-s.png"><img src="../assets/modular-s.png" width="592" alt="A modular transformation exchanges the torus cycles u and v, reversing one orientation. Its matrix in the reference basis is S."></a>
</p>

For a **bosonic** theory, the diagonal entries of the topological *T* matrix give the twists. The size of *S* gives the torus ground-state degeneracy. The vacuum entry fixes the vacuum-disk topological entanglement entropy, γ = −ln *S*₀₀, with 0 denoting the vacuum.

The bosonic Gauss sum fixes the chiral central charge modulo 8. For example, the [semion calculation](../INSTALL_AND_OPERATE.md#verify-a-category-and-interpret-its-braiding) gives 1 modulo 8. This bosonic prediction does not carry over to the fermion orbits.

For a **fermionic** theory, fusion with the local fermion pairs the labels. A pair has a common squared twist because binding the local fermion reverses the sign of the twist. The reduced *Ŝ* and *T̂*², when established, act on the pairs for antiperiodic boundary conditions along both cycles. The size of *Ŝ* gives the ground-state count in this spin structure. Use the reduced vacuum entry for the disk entropy. A calculation of parity-resolved torus dimensions for a specified spin extension requires the additional [extension, fermion and embedding](../guides/interpretation.md#spin-sectors-for-a-selected-extension).

Read the checks for each observable and its conventions before comparing with [numerical data](../NUMERICAL_SIMULATIONS.md#topological-signatures).

[Semion example](../../examples/semion/README.md) · [Run the interpreter](../guides/interpretation.md) · [Prediction conventions](../methods/predictions.md#from-category-to-realization)
