# Numerical agent benchmarks

[autoTQFT](../../README.md) · [Contents](../README.md) · [Lattice research](../LATTICE_MODELS.md) · [Numerical investigation](../NUMERICAL_SIMULATIONS.md)

The benchmarks evaluate how the **numerical agent** selects calculations and interprets finite-size observations when it has no access to the target phase.

The [paper’s results](benchmark-results.md) cover 15 candidate entries and two Ising controls. The catalogue below lists the current inputs, including cases outside that study.

[Model catalogue](#model-catalogue) · [Results in the literature](#results-in-the-literature) · [Agent results](benchmark-results.md) · [Run a small example](#a-small-calculation-with-testset-1)

<a id="benchmark-set"></a>

## Model catalogue

The [catalogue](../../harness/benchmarks/numerical/README.md) contains **22 cases in five testsets**. Testsets 1 and 2 supply the 16 inputs for [first-release evaluation](../ROADMAP.md#first-release-benchmark-and-publication-boundary). The other sets cover projected bands, infinite cylinders and SU(2) DMRG. Only the two projected models, 301 and 302, still need physical inputs.

Select a **case number** for diagnostics, methods and sizes. Torus GSD gives the expected ground-state degeneracy of the proposed phase. The phase and its predictions are withheld from the numerical agent.

| Case ID | Lattice model | Phase | Torus GSD | Model source |
| :--- | :--- | :--- | :---: | :--- |
| [101](testset-1.md#case-101) | Square-lattice toric code | ℤ₂ | 4 | [Kitaev 2003](https://arxiv.org/abs/quant-ph/9707021) |
| [102](testset-1.md#case-102) | Honeycomb, hard-core bosons, ν = ½ | U(1)₂ | 2 | [Zhu et al. 2013](https://arxiv.org/abs/1305.2255) |
| [103](testset-1.md#case-103) | Honeycomb, fermions, ν = ⅓ | U(1)₃ | 3 | [Zhu et al. 2013](https://arxiv.org/abs/1305.2255) |
| [104](testset-1.md#case-104) | Checkerboard, hard-core bosons, ν = ¼ | U(1)₄ | 4 | [Zhu et al. 2013](https://arxiv.org/abs/1305.2255) |
| [105](testset-1.md#case-105) | Square Ising ferromagnet | Broken ℤ₂ symmetry | 2 | [Project control](../../harness/benchmarks/numerical/set-1/case-105/model.json) |
| [106](testset-1.md#case-106) | Square Ising paramagnet | Trivial gapped phase | 1 | [Project control](../../harness/benchmarks/numerical/set-1/case-106/model.json) |
| [201](testset-2.md#case-201) | Checkerboard, hard-core bosons, ν = ½ | U(1)₂ | 2 | [Wang et al. 2011](https://arxiv.org/abs/1103.1686) |
| [202](testset-2.md#case-202) | Checkerboard, fermions, ν = ⅓ | U(1)₃ | 3 | [Sheng et al. 2011](https://arxiv.org/abs/1102.2658) |
| [203](testset-2.md#case-203) | Checkerboard, fermions, ν = ⅕ | U(1)₅ | 5 | [Sheng et al. 2011](https://arxiv.org/abs/1102.2658) |
| [204](testset-2.md#case-204) | Kapit–Mueller, hard-core bosons, ν = ½ | U(1)₂ | 2 | [Kapit & Mueller 2010](https://arxiv.org/abs/1005.3282) |
| [205](testset-2.md#case-205) | Honeycomb, bosons, ν = 1, nᵢ ≤ 2 | SU(2)₂ | 3 | [Zhu et al. 2014a](https://arxiv.org/abs/1308.3878) |
| [206](testset-2.md#case-206) | Kapit–Mueller, bosons, ν = 1, nᵢ ≤ 2 | SU(2)₂ | 3 | [Zhu et al. 2014a](https://arxiv.org/abs/1308.3878) |
| [207](testset-2.md#case-207) | Kapit–Mueller, bosons, ν = 3/2, nᵢ ≤ 3 | SU(2)₃ | 4 | [Zhu et al. 2014a](https://arxiv.org/abs/1308.3878) |
| [208-A](testset-2.md#case-208-a) | Square J₁–J₂–Jχ, (J₂, Jχ) = (0.5, 0.5) | Semion | 2 | [Yang et al. 2024](https://arxiv.org/abs/2401.03434) |
| [209](testset-2.md#case-209) | Kagome bow-tie ring exchange | Toric code | 4 | [Zhu et al. 2014b](https://doi.org/10.1088/1742-5468/2014/08/P08012) |
| [210](testset-2.md#case-210) | Kagome Heisenberg, J₂ = J₃ = 0.6 | U(1)<sub>±2</sub> | 2 + 2 | [Gong et al. 2014](https://arxiv.org/abs/1312.4519) |
| [301](testset-3.md#case-301) | Projected kagome band, fermions, ν = ⅓ | U(1)₃ candidate | 3 | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |
| [302](testset-3.md#case-302) | Projected honeycomb band, fermions, ν = ⅓ | U(1)₃ candidate | 3 | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |
| [401](testset-4.md#case-401) | Kagome Heisenberg and scalar chirality | Semion | 2 | [Bauer et al. 2014](https://arxiv.org/abs/1401.3017) |
| [501](testset-5.md#case-501) | Triangular J₁–J₂–Jχ, (J₂, Jχ) = (0.1, 0.2) | Semion | 2 | [Gong et al. 2017](https://arxiv.org/abs/1705.00510) |
| [502](testset-5.md#case-502) | Kagome Heisenberg, J₂ = J₃ = 0.5 | U(1)<sub>±2</sub> | 2 + 2 | [Gong et al. 2014](https://arxiv.org/abs/1312.4519) |
| [503](testset-5.md#case-503) | Square J₁–J₂–Jχ, (J₂, Jχ) = (0, 1) | Semion | 2 | [Zhang et al. 2024](https://arxiv.org/abs/2401.07461) |

- **Filling and interactions.** ν is the filling of the lowest band and nᵢ is the occupation at site *i*. Fermions are spinless. Cases 101 and 209 have toric-code order as their reference. The spin exchange parameters in the table are in units of J₁. Jχ couples scalar spin chiralities.
- **Degeneracy.** In case 105, spontaneous symmetry breaking accounts for the pair. For cases 210 and 502, the two time-reversed orders U(1)₂ and U(1)₋₂ each have two torus ground states. For case 302, [the gap may close as the system grows](testset-3.md#case-302).

## Results in the literature

The following tables collect calculations **from earlier papers, not from autoTQFT**. They link each observable to the paper reporting it and distinguish calculations at different couplings, sizes and geometries.

- [**Testset 1** — Small systems and Ising controls](testset-1.md)
- [**Testset 2** — Finite-system lattice models](testset-2.md)
- [**Testset 3** — Projected bands](testset-3.md)
- [**Testset 4** — Infinite-cylinder calculations](testset-4.md)
- [**Testset 5** — Spin models studied with SU(2) DMRG](testset-5.md)

## Agent results

[**Numerical results and limitations**](benchmark-results.md) · [**Table S2 data and scripts**](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/numerical-benchmark-v2.md)

The original square-lattice variants 208-A and 208-B correspond to **208-A and 503** today. Use the [identifier map](../../harness/benchmarks/numerical/README.md#current-and-historical-identifiers) when reading older studies, particularly for the reassigned case numbers 209 and 210.

[Numerical research reports](../reports/README.md#numerical-methods-and-benchmarks) · [How a study is assessed](../../harness/benchmarks/numerical/evaluation.md)

## A small calculation with Testset 1

<p align="center">
  <a href="../assets/testset-levels.svg"><img src="../assets/testset-levels.svg" width="640" alt="Five lowest energies relative to the lowest state for three Testset 1 inputs. The horizontal offsets separate coincident levels."></a>
</p>

The [laptop example](../../examples/testset-1/README.md) uses dense diagonalization for six models on seven finite lattices. Each short line above is an energy relative to the lowest state of that model. The horizontal offsets separate coincident levels. The example illustrates individual calculations. Reproducing an agent benchmark also requires the agent to choose its own measurements and interpret them.

[Inspect local spin](local-observables.md) · [Extract modular data](modular-data.md) · [Run a numerical study](../guides/numerical-research.md)
