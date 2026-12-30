# Fibonacci spin bilayer

Manuscript: SI H. Release: [v1](https://github.com/TanTsiChen/autoTQFT/releases/tag/manuscript-model-data-v1).

Category origin, semion compensation, bosonic precursor, spin-bilayer coupling trials, projected operators, finite spectra, local probes and MES overlaps.

Finite-size signatures compatible with Fibonacci order. The microscopic condensation and thermodynamic phase are not established; the twist calculation remains unresolved.

## Scientific research stages

- **Category input and verification**: Retained SU(2) level-3 data, its Fibonacci subcategory, source parameters and original exact verification records. These are supplied mathematical inputs to lattice research. (23 logical files.)
- **Early condensation proposal**: Application of the Fibonacci times anti-semion factorization to propose compensation by a semion layer; includes a microscopic hybridization diagnostic that does not establish a lattice realization. (13 logical files.)
- **Independent checks of the early proposal**: Original check report, mathematical controls and microscopic calculations, including adverse and limited conclusions. (77 logical files.)
- **Independent factorization studies**: Separate scientific analyses of factorization and semion cancellation. (3 logical files.)
- **Retained bosonic precursor**: Scientific reports retained by the subsequent spin and bosonic investigations. (78 logical files.)
- **Bosonic branch**: Collision-assisted and related interlayer studies. Adverse local-structure observations are retained; they do not rule out the entire model family. (131 logical files.)
- **Spin-bilayer calculations**: Interlayer-coupling trials through projected plaquette exchange, full spectra, coupling scans, local tests and modular-data estimates. Individual inquiry IDs link directly to their inputs, scripts and outputs. (1992 logical files.)
- **Remaining retained inputs and support**: Additional retained scientific inputs, inventories and reader support. (4 logical files.)

[File manifest](manifests/fibonacci-bilayer-v1.files.json), [stage-to-artifact links](manifests/fibonacci-bilayer-v1.trajectory.json), [file checksums](manifests/fibonacci-bilayer-v1.checksums.json).

Identical payloads are stored once and their logical paths are restored for
replay. Original and exported digests and export changes are recorded per file.

## Figure data

- **Fig. 1b: momentum-resolved spectrum**: `H/manuscript-values/spectrum.csv`. Manuscript drawing sources: `figures/fig1.tex`, `figures/fibonacci-spectrum.tex`.
- **SI H: coupling-scan plots**: `H/manuscript-values/coupling-scan.csv`. Manuscript drawing sources: `figures/fibonacci-bilayer-gaps.tex`, `figures/fibonacci-coupling-comparison.tex`.

## Execution and earlier publication

Retained research-process starts range from `2026-09-15T07:36:02.415Z` to `2026-11-11T09:23:20.070Z` (341 event anchors). These are process start timestamps, not a continuous calculation interval.

File digests identify the retained source versions. Earlier publication
commits are listed separately below.

- [`e588827a3`](https://github.com/TanTsiChen/autoTQFT/commit/e588827a3): Early spin-bilayer finite-evidence example; not the later coupling scan or complete trajectory.

The early categorical work, bosonic investigations and spin-bilayer research are indexed as separate stages. The spin-bilayer records cover inquiries I0001-I0048.

## Inspect and replay

In an unpacked collection:

```sh
python read_package.py . --restore ../model-replay
python -m pip install -r requirements-replay.txt
python ../model-replay/replay.py
```

This verifies the packaged files and replays the recorded numerical reductions.
The original calculation scripts and scientific records are also included.
A replay uses the recorded outputs; it does not perform a new eigensolve or
entropy optimization. Rerunning the original calculations requires their
numerical dependencies and specified inputs.

The research stages include the retained negative and unresolved results.
Human-interaction records, raw conversations, outer coordination sessions
and machine-access information are excluded.

## Package and checksum

[Download fibonacci-bilayer-v1.zip](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-model-data-v1/fibonacci-bilayer-v1.zip) (435,216,494 bytes).

SHA-256: `af67475185ee246f6bb077eff4fe8dbe3a153e239ec4ca605aa3e5d62180f1dc`.

Agent research records, calculation scripts, data and recorded numerical reductions supporting the manuscript.
