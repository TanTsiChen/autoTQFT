# Testset 4 — Infinite-cylinder calculations

[autoTQFT](../../README.md) · [Numerical agent benchmarks](benchmarks.md) · [All models](benchmarks.md#model-catalogue) · [Agent results](benchmarks.md#agent-results)

The spin-½ kagome Hamiltonian combines nearest-neighbour exchange and scalar spin chirality on oriented triangles, with coefficients cos θ and sin θ. Case 401 uses θ = 0.05π. The literature obtains the modular matrices from a finite torus **constructed from infinite-cylinder states**. This dependence on infinite DMRG (iDMRG) determines the testset.

[Results in the literature](#results-in-the-literature) · [Models and references](#models-and-references) · [Input manifest](../../harness/benchmarks/numerical/set-4/cases.json)

## Results in the literature

**These calculations come from the earlier literature, not from autoTQFT.** Each row cites the paper that reported it. For our agent's own calculations, see the [agent results](benchmark-results.md).

XC and XT denote the cylinder and torus geometries used in the reference. ES denotes the entanglement spectrum.

| Case ID | Diagnostic | Method | Size and geometry | Source |
| :--- | :--- | :--- | :--- | :--- |
| <a id="case-401"></a>**401** | Spectra and gaps | ED | Tori up to 36 sites | [Bauer et al. 2014](https://arxiv.org/abs/1401.3017) |
| 401 | Spin gap and edge entropy | Finite DMRG | XC4-0 cylinders up to 100 sites for the gap, open strips for edge entropy | [Bauer et al. 2014](https://arxiv.org/abs/1401.3017) |
| 401 | Anyon sectors and chiral real-space ES | iDMRG | Infinite XC8-4 and XC12-6 cylinders | [Bauer et al. 2014](https://arxiv.org/abs/1401.3017) |
| 401 | *S* and *T* from 60° rotation overlaps | iDMRG states | 48-site XT8-4 torus | [Bauer et al. 2014](https://arxiv.org/abs/1401.3017) |

The infinite-cylinder calculation selects anyon sectors before the rotation overlaps are evaluated. A direct low-energy calculation on a small torus tests a different part of the model. The [finite DMRG example](dmrg.md#run-a-six-site-heisenberg-chain) illustrates the solver available in autoTQFT.

## Models and references

The first paper defines the benchmark. The second studies the semion excitations of this spin model.

- [**401**](../../harness/benchmarks/numerical/set-4/case-401/model.json) · Kagome Heisenberg and scalar chirality — [Bauer et al. 2014](https://arxiv.org/abs/1401.3017), [Cincio et al. 2015](https://arxiv.org/abs/1506.03351)

[Physical input manifest](../../harness/benchmarks/numerical/set-4/cases.json) · [Detailed literature notes](../../harness/benchmarks/numerical/set-4/literature.md) · [Return to the model catalogue](benchmarks.md#model-catalogue)
