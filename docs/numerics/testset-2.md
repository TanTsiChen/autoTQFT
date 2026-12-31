# Testset 2 — Finite-system lattice models

[autoTQFT](../../README.md) · [Numerical agent benchmarks](benchmarks.md) · [All models](benchmarks.md#model-catalogue) · [Agent results](benchmarks.md#agent-results)

The reference calculations selected from the literature use finite tori or cylinders. Where the same model has several parameter choices, the table distinguishes which parameters were used for a particular observable. The first citation for each model below identifies the source used to build the benchmark.

[Results in the literature](#results-in-the-literature) · [Models and references](#models-and-references) · [Input manifest](../../harness/benchmarks/numerical/set-2/cases.json)

## Results in the literature

**These calculations come from the earlier literature, not from autoTQFT.** Each row cites the paper that reported it. For our agent's own calculations, see the [agent results](benchmark-results.md).

ED uses tori and DMRG uses cylinders. Dimensions give lattice periods in primitive units. ES denotes the entanglement spectrum.

| Case ID | Diagnostic | Method | Size and geometry | Source |
| :--- | :--- | :--- | :--- | :--- |
| <a id="case-201"></a>**201** | Two low states and gap | ED | 24, 32, 36, 40 sites on 4 × 3, 4 × 4, 6 × 3, 4 × 5 | [Wang et al. 2011](https://arxiv.org/abs/1103.1686) |
| 201 | Manifold Chern number | ED | Size unspecified | [Wang et al. 2011](https://arxiv.org/abs/1103.1686) |
| 201 | Torus entropy contrast | ED | 32 sites, 4 × 4 and 36 sites, 6 × 3 | [Zhu et al. 2013](https://arxiv.org/abs/1305.2255) |
| <a id="case-202"></a>**202** | Manifold Chern number | ED | 30 sites | [Sheng et al. 2011](https://arxiv.org/abs/1102.2658) |
| 202 | Torus entropy contrast | ED | 48 sites, 4 × 6 | [Zhu et al. 2013](https://arxiv.org/abs/1305.2255) |
| <a id="case-203"></a>**203** | Manifold Chern number at U = 1, V = 0.5 | ED | 40 sites | [Sheng et al. 2011](https://arxiv.org/abs/1102.2658) |
| <a id="case-204"></a>**204** | Two ground states and excitation gap | ED | 16 sites, 4 × 4 | [Kapit & Mueller 2010](https://arxiv.org/abs/1005.3282) |
| <a id="case-205"></a>**205** | *S*, sector entropy differences | ED | 24 sites, 3 × 4 | [Zhu et al. 2014a](https://arxiv.org/abs/1308.3878) |
| 205 | Manifold Chern number | ED | 20 sites | [Wang et al. 2012](https://arxiv.org/abs/1110.4980) |
| <a id="case-206"></a>**206** | *S*, particle ES, sector entropy differences, manifold Chern number | ED | 16 sites, 4 × 4 | [Zhu et al. 2014a](https://arxiv.org/abs/1308.3878) |
| <a id="case-207"></a>**207** | *S*, particle ES, sector entropy differences | ED | 16 sites, 4 × 4 | [Zhu et al. 2014a](https://arxiv.org/abs/1308.3878) |
| <a id="case-208-a"></a>**208-A** | *S* | ED | 32 sites, periods (4, 4) and (−4, 4) | [Yang et al. 2024](https://arxiv.org/abs/2401.03434) |
| 208-A | Real-space ES | SU(2) DMRG | 16 × 8 cylinder, 128 sites in the vacuum sector and 126 in the semion sector | [Yang et al. 2024](https://arxiv.org/abs/2401.03434) |
| <a id="case-209"></a>**209** | *S* and *T* | ED | 48 sites, 4 × 4 | [Zhu et al. 2014b](https://doi.org/10.1088/1742-5468/2014/08/P08012) |
| 209 | Permutation of ground-state sectors under 2π flux insertion | ED | 36 sites, 3 × 4 | [Zhu et al. 2014b](https://doi.org/10.1088/1742-5468/2014/08/P08012) |
| 209 | Topological entanglement entropy | ED | 36, 48, 60 sites on 3 × 4, 4 × 4, 5 × 4 | [Zhu et al. 2014b](https://doi.org/10.1088/1742-5468/2014/08/P08012) |
| <a id="case-210"></a>**210** | Four low states and *S* at J₂ = J₃ = 0.6 | ED | 36 sites, 4 × 3 | [Gong et al. 2014](https://arxiv.org/abs/1312.4519) |

- **203.** The benchmark uses V = 1. The Chern-number example in the reference uses V = 0.5.
- **204, 206 and 207.** The Kapit–Mueller inputs use half a flux quantum per plaquette.
- **205–207.** For these non-Abelian phases, differences between sector entropies test relative anyon quantum dimensions. They do not independently determine the vacuum disk entropy.
- **208-A.** Triangles are oriented counterclockwise. [Case 503](testset-5.md#case-503) is the clockwise variant with different couplings.
- **209.** The bow-tie exchanges act in the subspace with zero total spin along *z* on every hexagon.
- **210.** The kagome Heisenberg calculation at J₂ = J₃ = 0.6 resolves two topological sectors for each chirality. See [case 502](testset-5.md#case-502) for the cylinder results at 0.5.

## Models and references

The first reference for each model defines the benchmark. Additional references give related work on its construction or phase.

- [**201**](../../harness/benchmarks/numerical/set-2/case-201/model.json) · Checkerboard, hard-core bosons, ν = ½ — [Wang et al. 2011](https://arxiv.org/abs/1103.1686)
- [**202**](../../harness/benchmarks/numerical/set-2/case-202/model.json) · Checkerboard, fermions, ν = ⅓ — [Sheng et al. 2011](https://arxiv.org/abs/1102.2658), [Regnault & Bernevig 2011](https://arxiv.org/abs/1105.4867)
- [**203**](../../harness/benchmarks/numerical/set-2/case-203/model.json) · Checkerboard, fermions, ν = ⅕ — [Sheng et al. 2011](https://arxiv.org/abs/1102.2658)
- [**204**](../../harness/benchmarks/numerical/set-2/case-204/model.json) · Kapit–Mueller, hard-core bosons, ν = ½ — [Kapit & Mueller 2010](https://arxiv.org/abs/1005.3282), [Kapit et al. 2012](https://arxiv.org/abs/1109.4561)
- [**205**](../../harness/benchmarks/numerical/set-2/case-205/model.json) · Honeycomb, bosons, ν = 1, nᵢ ≤ 2 — [Zhu et al. 2014a](https://arxiv.org/abs/1308.3878), [Wang et al. 2012](https://arxiv.org/abs/1110.4980), [Zhu et al. 2015](https://arxiv.org/abs/1412.8115)
- [**206**](../../harness/benchmarks/numerical/set-2/case-206/model.json) · Kapit–Mueller, bosons, ν = 1, nᵢ ≤ 2 — [Zhu et al. 2014a](https://arxiv.org/abs/1308.3878), [Kapit & Mueller 2010](https://arxiv.org/abs/1005.3282), [Kapit et al. 2012](https://arxiv.org/abs/1109.4561)
- [**207**](../../harness/benchmarks/numerical/set-2/case-207/model.json) · Kapit–Mueller, bosons, ν = 3/2, nᵢ ≤ 3 — [Zhu et al. 2014a](https://arxiv.org/abs/1308.3878), [Kapit & Mueller 2010](https://arxiv.org/abs/1005.3282)
- [**208-A**](../../harness/benchmarks/numerical/set-2/case-208-A/model.json) · Square J₁–J₂–Jχ, (J₂, Jχ) = (0.5, 0.5) — [Yang et al. 2024](https://arxiv.org/abs/2401.03434), [Nielsen et al. 2013](https://arxiv.org/abs/1304.0717)
- [**209**](../../harness/benchmarks/numerical/set-2/case-209/model.json) · Kagome bow-tie ring exchange — [Zhu et al. 2014b](https://doi.org/10.1088/1742-5468/2014/08/P08012), [Balents et al. 2002](https://arxiv.org/abs/cond-mat/0110005), [Sheng & Balents 2005](https://arxiv.org/abs/cond-mat/0408639)
- [**210**](../../harness/benchmarks/numerical/set-2/case-210/model.json) · Kagome Heisenberg, J₂ = J₃ = 0.6 — [Gong et al. 2014](https://arxiv.org/abs/1312.4519), [Gong et al. 2015](https://arxiv.org/abs/1412.1571)

[Physical input manifest](../../harness/benchmarks/numerical/set-2/cases.json) · [Detailed literature notes](../../harness/benchmarks/numerical/set-2/literature.md) · [Return to the model catalogue](benchmarks.md#model-catalogue)
