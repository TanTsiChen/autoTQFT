# Testset 5 — Spin models studied with SU(2) DMRG

[autoTQFT](../../README.md) · [Numerical agent benchmarks](benchmarks.md) · [All models](benchmarks.md#model-catalogue) · [Agent results](benchmarks.md#agent-results)

The finite-cylinder calculations in the literature use DMRG with non-Abelian SU(2) symmetry. The current [TeNPy workflow](dmrg.md) can exploit Abelian charges such as total spin along the *z* axis. Its bond dimension counts states, whereas an SU(2) calculation can count whole multiplets. All three finite model definitions are available. Implementing the reference SU(2) method is a separate development goal.

[Results in the literature](#results-in-the-literature) · [Models and references](#models-and-references) · [Input manifest](../../harness/benchmarks/numerical/set-5/cases.json)

## Results in the literature

**These calculations come from the earlier literature, not from autoTQFT.** Each row cites the paper that reported it. For our agent's own calculations, see the [agent results](benchmark-results.md).

Cylinder sizes give length × circumference in lattice units. ES denotes the entanglement spectrum. iDMRG uses an infinite cylinder.

| Case ID | Diagnostic | Method | Size and geometry | Source |
| :--- | :--- | :--- | :--- | :--- |
| <a id="case-501"></a>**501** | Two sectors and chiral real-space ES | SU(2) DMRG | Cylinder circumferences 6, 8, 10, ES at 8 | [Gong et al. 2017](https://arxiv.org/abs/1705.00510) |
| 501 | Gap in each sector at Jχ = 0.2 | SU(2) DMRG | Finite cylinders with varying optimized length | [Gong et al. 2017](https://arxiv.org/abs/1705.00510) |
| <a id="case-502"></a>**502** | Real-space ES | SU(2) DMRG | 432 sites, 24 × 6 | [Gong et al. 2014](https://arxiv.org/abs/1312.4519) |
| 502 | Topological entanglement entropy | SU(2) DMRG | Cylinder circumferences 4, 5, 6 | [Gong et al. 2014](https://arxiv.org/abs/1312.4519) |
| 502 | Spin pumped by 2π flux insertion | U(1) DMRG | 288 sites, 24 × 4 | [Gong et al. 2014](https://arxiv.org/abs/1312.4519) |
| <a id="case-503"></a>**503** | Real-space ES | SU(2) DMRG | Cylinder circumference 8 | [Zhang et al. 2024](https://arxiv.org/abs/2401.07461) |
| 503 | Topological entanglement entropy | SU(2) DMRG | Cylinder circumferences 6, 8, 10 | [Zhang et al. 2024](https://arxiv.org/abs/2401.07461) |
| 503 | Spin pumped by 2π flux insertion | U(1) iDMRG | Infinite cylinder of circumference 8 | [Zhang et al. 2024](https://arxiv.org/abs/2401.07461) |

- **501.** The reference finds a robust odd-sector gap. The even-sector gap decreases as the optimized length grows.
- **502.** The spin pump and entropy measurements use J₂ = J₃ = 0.5. The modular *S* estimate in the same paper belongs to [case 210](testset-2.md#case-210) at 0.6.
- **503.** This is the former 208-B, with clockwise triangles and (J₂, Jχ) = (0, 1). The flux response uses an infinite cylinder. The entropy measurements use finite cylinders.

## Models and references

In units of J₁, Jχ multiplies the scalar spin chirality. The first paper in each row defines the benchmark. Additional references give closely related calculations.

- [**501**](../../harness/benchmarks/numerical/set-5/case-501/model.json) · Triangular J₁–J₂–Jχ, (J₂, Jχ) = (0.1, 0.2) — [Gong et al. 2017](https://arxiv.org/abs/1705.00510), [Wietek & Läuchli 2017](https://arxiv.org/abs/1604.07829)
- [**502**](../../harness/benchmarks/numerical/set-5/case-502/model.json) · Kagome Heisenberg, J₂ = J₃ = 0.5 — [Gong et al. 2014](https://arxiv.org/abs/1312.4519), [Gong et al. 2015](https://arxiv.org/abs/1412.1571)
- [**503**](../../harness/benchmarks/numerical/set-5/case-503/model.json) · Square J₁–J₂–Jχ, (J₂, Jχ) = (0, 1) — [Zhang et al. 2024](https://arxiv.org/abs/2401.07461), [Nielsen et al. 2013](https://arxiv.org/abs/1304.0717)

[Physical input manifest](../../harness/benchmarks/numerical/set-5/cases.json) · [Detailed literature notes](../../harness/benchmarks/numerical/set-5/literature.md) · [Return to the model catalogue](benchmarks.md#model-catalogue)
