# Scientific records for the manuscript lattice studies

[Download release v1](https://github.com/TanTsiChen/autoTQFT/releases/tag/manuscript-model-data-v1) · [SHA-256 checksums](SHA256SUMS).

The packages bring together the data, calculation scripts and scientific
records supporting the manuscript results and their research trajectories.
Each model page links the research stages to their original artifacts.
Data files read directly by manuscript figures are identified separately.

| Model | Manuscript | Scientific scope | Records |
| --- | --- | --- | --- |
| [Fibonacci spin bilayer](fibonacci-bilayer-v1.md) | SI H | Category origin, semion compensation, bosonic precursor, spin-bilayer coupling trials, projected operators, finite spectra, local probes and MES overlaps. | 2321 logical files, 1923 stored payloads |
| [Spin-1 honeycomb semion candidate](spin1-honeycomb-semion-v1.md) | SI I | Spin-1 model proposal, rectangular and tilted torus spectra, local tests, retained MES cuts and all recorded three-cut ordering branches. | 264 logical files, 247 stored payloads |
| [Two-species sparse-contact bosons](two-species-boson-v1.md) | SI J | Physical model and geometry, finite spectra and bounds, local observables, species-resolved Chern calculations and three-cut MES extraction. | 506 logical files, 415 stored payloads |

The Fibonacci collection starts with category inputs and verification, then
the condensation proposal and the bosonic and spin-bilayer investigations.
The other collections connect their model constructions to the numerical
studies reported in SI I and J. Scientific limitations are stated with the results.

[Catalog](catalog.json) and [review results](REVIEW.json) are machine-readable.
Regenerate this index and the model pages with `python render_index.py`.
The model archives are distributed as GitHub Release assets.

The [Table S2 benchmark release](https://github.com/TanTsiChen/autoTQFT/releases/tag/table-s2-benchmark-data-v1)
is a separate dataset.

The review covers the packaged content, source bindings, privacy checks and
recorded numerical reductions. The collection scope is the manuscript and
its scientific research trajectory.
