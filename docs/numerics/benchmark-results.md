# Numerical agent results

[autoTQFT](../../README.md) · [Contents](../README.md) · [Numerical investigation](../NUMERICAL_SIMULATIONS.md) · [Model catalogue](benchmarks.md)

The numerical agent investigated each Hamiltonian without knowing the proposed phase. It chose sizes, geometries and observables, then reported its physical interpretation and uncertainties. Comparison with the proposed order followed the assessment.

The paper covers **14 candidate models**. Two parameter choices for the square-lattice spin model give **15 entries**. The agent obtained an estimate of the modular matrix for each entry. Two additional studies used the [Ising ferromagnet and paramagnet](#ising-models) to test whether the agent could recognize conventional phases.

[Numerical results](#numerical-results-on-the-benchmark-models) · [What limits the interpretation](#what-limits-the-interpretation) · [Data and scripts](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/numerical-benchmark-v2.md)

## Numerical results on the benchmark models

The numerical agent obtained these results on finite tori (Table S2 of the paper). Select an ID for the previously reported calculations on that model. The [full catalogue](benchmarks.md#model-catalogue) includes additional testsets outside this benchmark.

- **q** is the candidate ground-state degeneracy at this size. [*w*/Δ](measurements.md#low-energy-spectrum) compares the splitting within the group with the gap to the next level.
- **ε<sub>S</sub>** = ‖*S*<sub>num</sub> − *S*<sub>th</sub>‖<sub>F</sub> / ‖*S*<sub>th</sub>‖<sub>F</sub> compares the [modular matrices](modular-data.md) in the recorded phase convention after aligning the sector labels and orientation. The fermionic entries use *Ŝ*.
- **Spins** are the topological spins, omitting the vacuum value 1. ±*i* denotes alternative assignments.
- **γ** is the [Kitaev–Preskill estimate](entropy.md) for finite regions. Each range spans the evaluated states. Paired entries show the dependence on region size, with 6 and 12 sites for case 210 and 4 and 9 sites for case 503.
- **Size and geometry** gives the number of sites followed by the dimensions in unit cells or the translation vectors of a tilted torus. Kapit–Mueller lengths use the square-lattice spacing. Where γ was computed on a different torus, a second line gives its size.

| Case ID | Lattice model | *q* | *w*/Δ | ε<sub>S</sub> | Spins | γ | Method | Size and geometry |
| :--- | :--- | :---: | ---: | ---: | :---: | :---: | :--- | :--- |
| [101](testset-1.md#case-101) | Square-lattice toric code | 4 | 0 | 2.09 × 10⁻⁹ | 1, 1, −1 | ln 2 | Stabilizer | 18 · 3 × 3<br>32 · 4 × 4 (γ) |
| [102](testset-1.md#case-102) | Honeycomb, hard-core bosons, ν = ½ | 2 | 0.01889 | 0.0218 | ≃ ±<i>i</i> | — | ED | 32 · 4 × 4 |
| [103](testset-1.md#case-103) | Honeycomb, fermions, ν = ⅓ | 3 | 0.24543 | 0.0095 | — | — | ED | 30 · (4,−1), (−1,4) |
| [104](testset-1.md#case-104) | Checkerboard, hard-core bosons, ν = ¼ | 4 | 0.01511 | 0.0127 | — | 0.367–0.396 | ED | 40 · 4 × 5<br>32 · 4 × 4 (γ) |
| [201](testset-2.md#case-201) | Checkerboard, hard-core bosons, ν = ½ | 2 | 0.01667 | 0.0128 | ≃ ±<i>i</i> | 0.3682–0.3684 | ED | 32 · 4 × 4 |
| [202](testset-2.md#case-202) | Checkerboard, fermions, ν = ⅓ | 3 | 1.90783 | 0.0268 | — | 0.272–0.304 | ED | 36 · (3,3), (−3,3) |
| [203](testset-2.md#case-203) | Checkerboard, fermions, ν = ⅕ | 5 | 0.06966 | 0.0054 | — | 0.1814 | ED | 50 · 5 × 5 |
| [204](testset-2.md#case-204) | Kapit–Mueller, hard-core bosons, ν = ½ | 2 | 3.10 × 10⁻¹⁴ | 0.0030 | ≃ ±<i>i</i> | 0.138–0.160 | ED | 24 · (4,2), (−4,4)<br>24 · 6 × 4 (γ) |
| [205](testset-2.md#case-205) | Honeycomb, bosons, ν = 1, nᵢ ≤ 2 | 3 | 0.22104 | 0.1392 | — | — | ED | 16 · (3,−1), (−1,3) |
| [206](testset-2.md#case-206) | Kapit–Mueller, bosons, ν = 1, nᵢ ≤ 2 | 3 | 1.56 × 10⁻¹² | 0.0277 | — | 0.422–0.551 | ED | 16 · 4 × 4 |
| [207](testset-2.md#case-207) | Kapit–Mueller, bosons, ν = 3/2, nᵢ ≤ 3 | 4 | 4.45 × 10⁻¹² | 0.0694 | — | — | ED (levels)<br>flat‑band states (*S*) | 16 · 4 × 4 |
| [208-A](testset-2.md#case-208-a) | Square J₁–J₂–Jχ, (J₂, Jχ) = (0.5, 0.5) | 2 | 0.04076 | 0.0849 | ≃ ±<i>i</i> | 0.408–0.432 | ED | 24 · (1,5), (−5,−1) |
| [209](testset-2.md#case-209) | Kagome bow-tie ring exchange | 4 | 0.19105 | 0.0045 | — | 0.375–0.396 | ED | 48 · 4 × 4 |
| [210](testset-2.md#case-210) | Kagome Heisenberg, J₂ = J₃ = 0.6 | 2+2 | 1.16495 | 0.1100 | ≃ ±<i>i</i> | 0.106–0.110<br>0.452–0.478 | ED | 24 · (2,1), (−2,3) |
| [503](testset-5.md#case-503) | Square J₁–J₂–Jχ, (J₂, Jχ) = (0, 1) | 2 | 0.34153 | 0.0826 | ≃ ±<i>i</i> | 0.168–0.173<br>0.437–0.501 | ED | 18 · (3,3), (−3,3) |

Most entries use ED. For the toric code (101), the agent used stabilizer ground states and three-cut MES overlaps, with ED checks on smaller systems. For the Kapit–Mueller model at ν = 3/2 (207), ED gave the spectrum. A separate autonomous study obtained *S* from states constructed in the flat-band many-body space with at most three bosons per site and checked against the original Hamiltonian.

## What limits the interpretation

**Does a small matrix error imply a well-isolated ground space?** In case 202, the estimated *Ŝ* differs from the prediction by only 0.0268 in relative Frobenius norm. Yet *w*/Δ exceeds one. On this torus the three low states span a wider energy interval than the gap to the fourth state.

**Which states enter the measurement?** For kagome Heisenberg (210), the four singlets form two pairs of opposite chirality. The ratio *w*/Δ uses all four. The modular estimate uses the positive-chirality pair. Local bond observables still distinguish states within that pair, and entropy minimization over all four favoured nonchiral states. The interpretation therefore depends on selecting a chiral subspace.

**What changes with geometry?** The square-lattice spin cases A and B in Table S2 correspond to 208-A and 503. In case 503 the estimate of *S* depends on the cut. On the same 18-site torus the [disk entropy estimate](entropy.md) ranges from 0.168 to 0.173 for four-site regions and from 0.437 to 0.501 for nine-site regions. Each range spans the states evaluated. Several semion candidates also leave the sign of the topological spin unresolved.

## Ising models

- [**105 · Ferromagnet**](testset-1.md#case-105). Both parity eigenstates have zero magnetization. Their superpositions can have nearly opposite saturated magnetizations. The agent identified spontaneous symmetry breaking as the origin of the near-degeneracy.
- [**106 · Paramagnet**](testset-1.md#case-106). The agent found a unique ground state and rapidly decaying connected correlations. It checked the interpretation with DMRG on an open 6 × 6 square, increasing the bond dimension from 32 to 64.

[Run a smaller calculation on a laptop](../../examples/testset-1/README.md) · [Inspect the benchmark data and scripts](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/numerical-benchmark-v2.md)
