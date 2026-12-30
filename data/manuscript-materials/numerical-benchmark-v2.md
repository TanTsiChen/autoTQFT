# Numerical benchmarks

[Overview](README.md) · [Download ZIP](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-materials-v1/numerical-benchmark-v2.zip) · [File checksums](manifests/numerical-benchmark-v2.sha256) · [Dates and commits](history.md)

The 15 entries in Table S2 cover 14 model families. The two square-lattice spin variants have different Hamiltonian parameters. SI G also reports two Ising controls.

| File in the ZIP | Contents |
| --- | --- |
| `BENCHMARK_RESULTS.md` and `results.csv` | Tabulated observables and geometries |
| `data.json` | Hamiltonians, physical constraints and numerical measurements |
| `ISING.md` and `ising-controls.json` | Ferromagnetic and paramagnetic controls |
| `calculation-code/SOURCE_FILES.json` | List of calculation scripts and their digests |

Run `python3 verify.py` from the extracted directory with Python 3.9 or later. It recomputes reported quantities from retained measurements. Fresh eigensolves, DMRG sweeps and entropy minimizations require the numerical software. The enclosed `README.md` gives the input preparation and calculation order.

The [first edition](https://github.com/TanTsiChen/autoTQFT/releases/tag/table-s2-benchmark-data-v1) contains the same Table S2 results. This edition adds the Ising results and scripts and restores the kagome ring-exchange scripts.
