# Numerical Testset 1

[autoTQFT](../../README.md) · [Contents](../../docs/README.md) · [Getting started](../../docs/INSTALL_AND_OPERATE.md)

Explore six lattice models on a laptop, from the toric code and fractional
Chern insulators to the transverse-field Ising model.

After [installing the Python dependencies](../../docs/INSTALL_AND_OPERATE.md#first-installation),
run the [Testset 1 script](run.py) from the repository root.

```sh
source .autotqft/env.local
"$AUTOTQFT_PYTHON" -B examples/testset-1/run.py
```

## Low-energy spectra

The script prints the five lowest energies relative to the ground state for each torus. Look first at the **toric code** (101) and the **Ising ferromagnet** (105). In each case a group of low-lying states is separated by a gap from the rest of the spectrum.

```text
Testset 1    cells   dim    First five energies relative to the ground state
case-101     2x2     256    0.0000000 0.0000000 0.0000000 0.0000000 4.0000000
case-105     3x3     512    0.0000000 0.0000011 7.8069554 7.8099606 7.9041799
```

<details>
<summary>All six models, lattice sizes and input files</summary>

The [six benchmark models](../../harness/benchmarks/numerical/set-1/README.md) use periodic boundary conditions. Torus dimensions are given in unit cells. Each case folder contains the Hamiltonian and the physical constraints in separate JSON files.

| Inputs | Model | Torus | Sites |
| --- | --- | ---: | ---: |
| [Case 101](../../harness/benchmarks/numerical/set-1/case-101/) | Toric code | 2 × 2 | 8 |
| [Case 102](../../harness/benchmarks/numerical/set-1/case-102/) | Honeycomb, hard-core bosons at filling 1/2 | 2 × 2, 2 × 3 | 8, 12 |
| [Case 103](../../harness/benchmarks/numerical/set-1/case-103/) | Honeycomb, spinless fermions at filling 1/3 | 3 × 2 | 12 |
| [Case 104](../../harness/benchmarks/numerical/set-1/case-104/) | Checkerboard, hard-core bosons at filling 1/4 | 2 × 4 | 16 |
| [Case 105](../../harness/benchmarks/numerical/set-1/case-105/) | Transverse-field Ising ferromagnet | 3 × 3 | 9 |
| [Case 106](../../harness/benchmarks/numerical/set-1/case-106/) | Transverse-field Ising paramagnet | 3 × 3 | 9 |

In cases 102–104, filling is the number of particles per unit cell. The
script applies each model's particle-number constraint before diagonalization.
The largest matrix in this example is 512 × 512.

The toric code has four ground states at energy −8 and a gap of 4. In the Ising paramagnet the ground state is unique and the gap is about 5.55.

</details>

> [!TIP]
> Compare the two sizes in **case 102**. On the 2 × 2 honeycomb torus, the second and third levels coincide. On the 2 × 3 torus, the lowest two states have a splitting of 0.00043 and a gap of about 0.37 to the next level.

<p align="center">
  <a href="../../docs/assets/testset-levels.svg"><img src="../../docs/assets/testset-levels.svg" width="630" alt="First five relative energies of three Testset 1 models. Levels are offset horizontally to show multiplicity."></a>
</p>

## Local spin measurements

**Can one spin tell the low-energy states apart?** The script projects the Pauli *Z* operator of one spin onto the low-energy subspace. The extreme eigenvalues give the range of local magnetizations over all normalized superpositions.

| Model | Low-energy states | Range of ⟨*Z*⟩ |
| --- | ---: | ---: |
| Toric code | 4 | 0 to numerical precision |
| Ising ferromagnet | 2 | −0.9921 to +0.9921 |

In the ferromagnet, superpositions of the two lowest states can have **opposite local magnetizations**. In the toric code, the expectation value stays the same throughout the ground space.

## Modular S matrix

<p align="center">
  <a href="../../docs/assets/torus-cuts.png"><img src="../../docs/assets/torus-cuts.png" width="490" alt="The three cylinder cuts used for the toric code, along u, v and u + v."></a>
</p>

For the toric code, the [three-cut method](../../docs/numerics/modular-data.md#mes-overlaps) uses winding numbers (1, 0), (0, 1) and (1, 1). For each cut the script starts from 32 superpositions of the ground states and checks that the four distinct minimally entangled states form an orthonormal basis.

Combining the three overlap matrices gives the modular *S* matrix.

```text
 0.5   0.5   0.5   0.5
 0.5   0.5  -0.5  -0.5
 0.5  -0.5   0.5  -0.5
 0.5  -0.5  -0.5   0.5
```

The negative entries encode the **mutual braiding phase of −1** between
distinct nontrivial anyons. The calculation leaves their labels undetermined.

[Source code for `modular.s_from_three_cuts`](../../prototype/autotqft/numerical/modular.py)


[Exact diagonalization](../../docs/numerics/solvers.md) · [Local indistinguishability](../../docs/numerics/local-observables.md) · [Modular data](../../docs/numerics/modular-data.md) · [Numerical agent benchmarks](../../docs/numerics/benchmarks.md)
