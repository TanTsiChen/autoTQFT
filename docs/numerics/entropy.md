# Topological entanglement entropy

[autoTQFT](../../README.md) · [Contents](../README.md) · [Lattice research](../LATTICE_MODELS.md) · [Numerical investigation](../NUMERICAL_SIMULATIONS.md)

A disk in a gapped topological phase has a universal correction to the leading boundary contribution to its entanglement entropy. To estimate this correction on a lattice, choose three adjacent regions inside the disk.

<p align="center">
  <a href="../assets/entropy-regions.png"><img src="../assets/entropy-regions.png" width="504" alt="A disk divided into regions A, B and C and the lattice sites assigned to each region."></a>
</p>

## From a disk to lattice sites

Use the geometry of the lattice to assign each site to **A**, **B**, **C** or the exterior. Check that the three regions and their unions have the intended connectivity. On a torus a disk must not wind around a periodic direction.

## The Kitaev–Preskill estimate

For one state, compute the von Neumann entropies of all three regions, their pairwise unions and the full disk. The [Kitaev–Preskill combination](https://arxiv.org/abs/hep-th/0510092) cancels the leading boundary terms.

<p align="center">γ<sub>KP</sub> = −<i>S</i><sub>A</sub> − <i>S</i><sub>B</sub> − <i>S</i><sub>C</sub> + <i>S</i><sub>AB</sub> + <i>S</i><sub>AC</sub> + <i>S</i><sub>BC</sub> − <i>S</i><sub>ABC</sub></p>

The [`entanglement.entropy_subtraction` function](../../prototype/autotqft/numerical/entanglement.py) evaluates the combination from a region entropy function and site sets. Keep the state, entropy convention and site ordering fixed for all seven regions. [Calculate all seven terms in Python](../reference/measurements.md#entropy-of-a-disk).

> [!NOTE]
> On a small lattice, the result can depend strongly on the region sizes and shapes. An independent entropy estimate can support a phase assignment. A value inferred from the modular *S* matrix shares the evidence behind *S*.

[Coordinates and winding](../../prototype/autotqft/numerical/entanglement.md#regions-and-state-coordinates) · [Other entanglement measures](../../prototype/autotqft/numerical/entanglement.md#what-each-method-measures)
