# Modular data

[autoTQFT](../../README.md) · [Contents](../README.md) · [Lattice research](../LATTICE_MODELS.md) · [Numerical investigation](../NUMERICAL_SIMULATIONS.md)

<a id="extracting-modular-data"></a>

[Geometry](#from-the-torus-to-a-lattice-cut) · [MES](#minimally-entangled-states) · [Two or three cuts](#mes-overlaps) · [Python calculation](#calculating-overlaps)

## From the torus to a lattice cut

<p align="center">
  <a href="../assets/torus-unfolded.png"><img src="../assets/torus-unfolded.png" width="562" alt="A torus with cycles u and v and a flat periodic lattice. Horizontal and vertical paths on the lattice close around the corresponding cycles."></a>
</p>

Unfold the torus along the cycles *u* and *v*. In the rectangle, identify the left edge with the right edge and the bottom edge with the top edge. A strip winding around one cycle forms a cylinder. Its two boundaries divide the torus into that cylinder *A* and its complement.

## Minimally entangled states

The energy eigenstates on a finite torus can be superpositions of the [states labelled by anyon type](measurements.md#ground-states-on-a-torus). To extract modular data from a candidate ground-state subspace, search for **minimally entangled states (MES)** for different spatial cuts and calculate their overlaps ([Zhang et al. 2012](https://arxiv.org/abs/1111.2342), [Zhu et al. 2013](https://arxiv.org/abs/1305.2255), [Zhu et al. 2014](https://arxiv.org/abs/1308.3878)).

For each cut, vary the coefficients of a normalized superposition of the *q* orthonormal low-energy states. Trace out the complement of *A* to obtain ρ<sub>A</sub>. The default search minimizes the second Rényi entropy *S*₂ = −ln Tr(ρ<sub>A</sub>²). Each local minimum gives a candidate MES. Repeat the search from different initial superpositions and compare the states to identify distinct minima.

The diagrams below label cylinders winding along *u*, *v* and *u* + *v* by 1, 2 and 3. Shading marks *A*.

<a id="mes-overlaps"></a>

<p align="center">
  <a href="../assets/mes-overlaps.png"><img src="../assets/mes-overlaps.png" width="752" alt="Cuts of a torus along u, v and u + v with the two- and three-cut overlap formulas for the modular S matrix."></a>
</p>

An arrow from cut *ν* to cut *μ* denotes the phase-fixed overlap matrix *X*<sup>(*μ*, *ν*)</sup> between the two MES bases.

## Estimating *S* from the overlaps

- **Two cuts** require a correspondence between the anyon labels of both bases and a choice of vacuum in each.
- The [**three-cut method**](https://arxiv.org/abs/1412.0677) uses an additional cut along *u* + *v*. The three overlap matrices give an estimate in the ordering of the first basis, assuming that the first MES on each cut corresponds to an Abelian anyon.

> [!IMPORTANT]
> Each cut must resolve a basis of the **same low-energy subspace**. Different starting states can converge to the same entropy minimum. Check the overlaps before counting distinct states.

The winding directions and the modular transformations must be compatible with the boundary conditions. For fermions with antiperiodic boundary conditions around both cycles, the corresponding theoretical data are the reduced *Ŝ* and *T̂*². Specify the spin structure when interpreting a measurement.

The three-cut method can also constrain the topological spins. In a bosonic theory these determine *T* up to an overall phase. Different choices of vacuum and reference anyon can leave several candidates.

[MES entropy objective](../../prototype/autotqft/numerical/entanglement.md#choosing-the-mes-entropy-objective) · [Modular *S* matrix of the toric code](../../examples/testset-1/README.md#modular-s-matrix) · [Cut orientations and labelling conventions](../../prototype/autotqft/numerical/entanglement.md#conditional-modular-routes)

<details>
<summary>Python source code for MES and modular data</summary>

- [`mes.minimize_entropy`](../../prototype/autotqft/numerical/mes.py) for ED eigenvectors
- [`mps_mes.minimize_entropy`](../../prototype/autotqft/numerical/mps_mes.py) for matrix product states
- [`modular`](../../prototype/autotqft/numerical/modular.py) for phase conventions, overlap matrices and topological spin estimates

</details>


## Calculating overlaps

In the [runnable toric code example](../../examples/testset-1/run.py), `geometry.torus_band(normal)` selects a region by its **normal**. The three normals `(0, -1)`, `(1, 0)` and `(1, -1)` select strips parallel to *u*, *v* and *u* + *v*. For each cut, `mes.minimize_entropy` returns the candidate states in a common frame. The example removes repeated minima and checks orthonormality.

With MES bases `a`, `b` and `c` as columns in the same Hilbert space, use the complete complex overlaps.

```python
from autotqft.numerical import modular

def three_cut_s(a, b, c):
    return modular.s_from_three_cuts(
        b.conj().T @ a, b.conj().T @ c, c.conj().T @ a
    )["S"]
```

## Reading a finite-size estimate

Check that the cuts resolve the same low-energy space, inspect the overlaps between distinct minima and vary the positions or widths of the cylinders. Near-degenerate minima can leave the ordering of states ambiguous. Retain these ambiguities and any departure from unitarity with the estimate.

[Modular data from a category](../category/interpreter.md#relate-the-data-to-observables) · [Measurement API](../reference/measurements.md)
