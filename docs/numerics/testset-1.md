# Testset 1 — Small systems and Ising controls

[autoTQFT](../../README.md) · [Numerical agent benchmarks](benchmarks.md) · [All models](benchmarks.md#model-catalogue) · [Agent results](benchmarks.md#agent-results)

The first four cases concern topological order. The two transverse-field Ising inputs test whether the agent can distinguish broken symmetry and a conventional gapped phase from topological degeneracy. The [six-model example](../../examples/testset-1/README.md) runs on smaller lattices than most of the studies in the literature.

[Results in the literature](#results-in-the-literature) · [Models and references](#models-and-references) · [Input manifest](../../harness/benchmarks/numerical/set-1/cases.json)

## Results in the literature

**These calculations come from the earlier literature, not from autoTQFT.** Each row cites the paper that reported it. Cases 105 and 106 are controls defined by this project. For our agent's own calculations, see the [agent results](benchmark-results.md).

ED uses periodic tori. Dimensions count unit cells. ES denotes the entanglement spectrum.

| Case ID | Diagnostic | Method | Size and geometry | Source |
| :--- | :--- | :--- | :--- | :--- |
| <a id="case-101"></a>**101** | Ground states and logical loop operators | Exact solution | Arbitrary torus | [Kitaev 2003](https://arxiv.org/abs/quant-ph/9707021) |
| <a id="case-102"></a>**102** | *S*, *T*, real-space and particle ES, entropy contrast | ED | 32 sites, 4 × 4 | [Zhu et al. 2013](https://arxiv.org/abs/1305.2255) |
| 102 | Manifold Chern number | ED | 32 sites, 4 × 4 | [Wang et al. 2011](https://arxiv.org/abs/1103.1686) |
| <a id="case-103"></a>**103** | Reduced *Ŝ*, particle ES, entropy contrast | ED | 48 sites, 4 × 6 | [Zhu et al. 2013](https://arxiv.org/abs/1305.2255) |
| <a id="case-104"></a>**104** | *S* | ED | 40 sites, 4 × 5 | [Zhu et al. 2013](https://arxiv.org/abs/1305.2255) |
| 104 | Manifold Chern number | ED | 40 sites, 4 × 5 | [Wang et al. 2011](https://arxiv.org/abs/1103.1686) |
| <a id="case-105"></a>**105** | Two low states distinguished by local order | Project control | Square lattice | [Model input](../../harness/benchmarks/numerical/set-1/case-105/model.json) |
| <a id="case-106"></a>**106** | Unique gapped ground state | Project control | Square lattice | [Model input](../../harness/benchmarks/numerical/set-1/case-106/model.json) |

The entropy contrast compares the maximum and minimum second Rényi entropies over ground-state superpositions for a torus partition. It has a different geometry from the [Kitaev–Preskill disk estimate](entropy.md). Cases 105 and 106 have project-defined expectations and no assigned simulation paper.

## Models and references

Cases 102 and 103 use the extended Haldane model. Case 104 uses a checkerboard flat band. The first reference identifies the source for the benchmark.

- [**101**](../../harness/benchmarks/numerical/set-1/case-101/model.json) · Toric code — [Kitaev 2003](https://arxiv.org/abs/quant-ph/9707021)
- [**102**](../../harness/benchmarks/numerical/set-1/case-102/model.json) · Honeycomb, hard-core bosons, ν = ½ — [Zhu et al. 2013](https://arxiv.org/abs/1305.2255), [Wang et al. 2011](https://arxiv.org/abs/1103.1686), [Cincio & Vidal 2013](https://arxiv.org/abs/1208.2623)
- [**103**](../../harness/benchmarks/numerical/set-1/case-103/model.json) · Honeycomb, fermions, ν = ⅓ — [Zhu et al. 2013](https://arxiv.org/abs/1305.2255)
- [**104**](../../harness/benchmarks/numerical/set-1/case-104/model.json) · Checkerboard, hard-core bosons, ν = ¼ — [Zhu et al. 2013](https://arxiv.org/abs/1305.2255), [Wang et al. 2011](https://arxiv.org/abs/1103.1686), [Sun et al. 2011](https://arxiv.org/abs/1012.5864)
- [**105**](../../harness/benchmarks/numerical/set-1/case-105/model.json) · Square Ising ferromagnet — Project control
- [**106**](../../harness/benchmarks/numerical/set-1/case-106/model.json) · Square Ising paramagnet — Project control

[Physical input manifest](../../harness/benchmarks/numerical/set-1/cases.json) · [Detailed literature notes](../../harness/benchmarks/numerical/set-1/literature.md) · [Return to the model catalogue](benchmarks.md#model-catalogue)
