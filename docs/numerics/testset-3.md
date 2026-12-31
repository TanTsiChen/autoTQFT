# Testset 3 — Projected bands

[autoTQFT](../../README.md) · [Numerical agent benchmarks](benchmarks.md) · [All models](benchmarks.md#model-catalogue) · [Agent results](benchmarks.md#agent-results)

Both cases use spinless fermions at one particle per three **retained band orbitals**. The reference flattens the lowest band, takes an infinite band gap and projects the interaction into that band. One orbital remains per unit cell. The number of physical sites before projection differs between lattices.

> [!IMPORTANT]
> Both [input pairs](../../harness/benchmarks/numerical/set-3/cases.json) are pending. A real-space Hamiltonian for case 103 would include degrees of freedom omitted by this projection.

[Results in the literature](#results-in-the-literature) · [Models and references](#models-and-references) · [Input manifest](../../harness/benchmarks/numerical/set-3/cases.json)

## Results in the literature

**These calculations come from the earlier literature, not from autoTQFT.** Each row cites the paper that reported it. For our agent's own calculations, see the [agent results](benchmark-results.md).

ED denotes exact diagonalization on a torus after projection. ES denotes the entanglement spectrum.

| Case ID | Diagnostic | Method | Size and geometry | Source |
| :--- | :--- | :--- | :--- | :--- |
| <a id="case-301"></a>**301** | Three low states | Projected ED | 6 × 4, 6 × 5, 6 × 6 cells, originally 72, 90, 108 sites | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |
| 301 | Gap scaling | Projected ED | Widths 3, 4, 5, 6 at fixed filling | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |
| 301 | Three-state spectral flow under flux insertion | Projected ED | 10 particles in 30 orbitals, 6 × 5 | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |
| 301 | Particle ES | Projected ED | 12 particles in 36 orbitals, 6 × 6 | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |
| <a id="case-302"></a>**302** | Three low states | Projected ED | 6 × 4, 6 × 5, 6 × 6 cells, originally 48, 60, 72 sites | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |
| 302 | Gap scaling | Projected ED | Widths 3, 4, 5, 6 at fixed filling | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |
| 302 | Three-state spectral flow under flux insertion | Projected ED | 10 particles in 30 orbitals, 6 × 5 | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |
| 302 | Quasihole counting | Projected ED | 7 particles in 24 orbitals, 6 × 4 | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |
| 302 | Particle ES | Projected ED | 12 particles in 36 orbitals, 6 × 6 | [Wu et al. 2012](https://arxiv.org/abs/1111.1172) |

**The gap extrapolations differ.** The kagome study reports a finite extrapolated gap. For the honeycomb case, the authors caution that the gap appears to close for the parameters studied. The three-state structure on small tori alone cannot resolve this distinction. The entropy spectra here use a particle partition.

The related honeycomb study below treats a real-space model including higher-band degrees of freedom. Its stability results have a different scope from the projected benchmark.

## Models and references

The first paper defines the projected calculation. Both Hamiltonians still require preparation. The case links open the input specification.

- [**301**](../../harness/benchmarks/numerical/set-3/README.md) · Projected kagome band, fermions, ν = ⅓ — [Wu et al. 2012](https://arxiv.org/abs/1111.1172), [Liu & Bergholtz 2013](https://arxiv.org/abs/1209.5310)
- [**302**](../../harness/benchmarks/numerical/set-3/README.md) · Projected honeycomb band, fermions, ν = ⅓ — [Wu et al. 2012](https://arxiv.org/abs/1111.1172), [Grushin et al. 2015](https://arxiv.org/abs/1407.6985)

[Physical input manifest](../../harness/benchmarks/numerical/set-3/cases.json) · [Detailed literature notes](../../harness/benchmarks/numerical/set-3/literature.md) · [Return to the model catalogue](benchmarks.md#model-catalogue)
