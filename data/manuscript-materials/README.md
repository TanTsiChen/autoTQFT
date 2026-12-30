# Agentic exploration of topological quantum matter

[Download the four archives](https://github.com/TanTsiChen/autoTQFT/releases/tag/manuscript-materials-v1) · [Category timeline](category-timeline.md) · [Other research records](history.md) · [Checksums](SHA256SUMS) · [Machine-readable catalogue](catalog.json)

Select a guide for the files and commands that reproduce a result. Each ZIP can be used separately. The [autoTQFT source snapshot](https://github.com/TanTsiChen/autoTQFT/tree/86193a3a421e22ea33d8e792b3f38f557b606df0) and [installation instructions](https://github.com/TanTsiChen/autoTQFT/blob/86193a3a421e22ea33d8e792b3f38f557b606df0/docs/INSTALL_AND_OPERATE.md) describe the research software.

| Manuscript | Guide | Contents | Archive |
| --- | --- | --- | --- |
| Fig. 2 and SI C–E | [Category construction and braiding](manuscript-categories.md) | Fusion data, centre coordinates, verification programs and qutrit gates | [Download ZIP](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-materials-v1/manuscript-categories.zip) |
| Methods | [AnyonWiki verification](anyonwiki-verification.md) | Catalogue entries, distinct inputs and checks of the failed equations | [Download ZIP](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-materials-v1/anyonwiki-verification.zip) |
| SI G and Table S2 | [Numerical benchmarks](numerical-benchmark-v2.md) | Measurements, Hamiltonians, calculation scripts and two Ising controls | [Download ZIP](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-materials-v1/numerical-benchmark-v2.zip) |
| Figs. 1–5 and SI | [Figure sources and data](manuscript-figures.md) | Editable figures, three source tables and a build script | [Download ZIP](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-materials-v1/manuscript-figures.zip) |

## Lattice models

The [model data release](https://github.com/TanTsiChen/autoTQFT/releases/tag/manuscript-model-data-v1) contains the research records, scripts and numerical data for the three studies. Each guide identifies the calculations behind the finite-size results and their limitations.

| Manuscript | Guide | Results |
| --- | --- | --- |
| Figs. 1b and 3, SI H | [Fibonacci spin bilayer](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/fibonacci-bilayer-v1.md) | Condensation mechanism, interlayer couplings, spectra, local probes and modular data |
| SI I | [Spin-1 honeycomb model](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/spin1-honeycomb-semion-v1.md) | Rectangular and tilted tori, local tests and three-cut estimates |
| SI J | [Two-species bosons](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/two-species-boson-v1.md) | Spectral bounds, species-resolved Chern numbers and modular data |

The [original Table S2 release](https://github.com/TanTsiChen/autoTQFT/releases/tag/table-s2-benchmark-data-v1) remains available. The [expanded benchmark](numerical-benchmark-v2.md) adds calculation scripts and the two Ising controls. The Table S2 measurements are unchanged.

## Verify the downloads

Save [SHA256SUMS](SHA256SUMS) next to the downloaded ZIPs. For example, to check the figure archive and its contents, run the following commands in that directory with [the figure manifest](manifests/manuscript-figures.sha256) saved there as well.

```sh
grep '  manuscript-figures.zip$' SHA256SUMS | shasum -a 256 -c -
unzip manuscript-figures.zip
shasum -a 256 -c manuscript-figures.sha256
```

GitHub also generates two source archives for the tag. The four data packages are the separately named ZIPs linked above.
