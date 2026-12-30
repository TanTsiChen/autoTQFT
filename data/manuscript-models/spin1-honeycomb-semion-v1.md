# Spin-1 honeycomb semion candidate

Manuscript: SI I. Release: [v1](https://github.com/TanTsiChen/autoTQFT/releases/tag/manuscript-model-data-v1).

Spin-1 model proposal, rectangular and tilted torus spectra, local tests, retained MES cuts and all recorded three-cut ordering branches.

Finite-size semion-type signatures; the retained modular data do not uniquely establish the chirality. The original target was different from the inferred semion candidate.

## Scientific research stages

- **Original model proposal**: Model, physical constraints, proposal and mathematical source definition recovered against the original material digests. (4 logical files.)
- **Model and public reader**: Physical model input and existing public reader. (8 logical files.)
- **Initial numerical investigation**: Rectangular-torus spectra, local tests, bounds and entanglement analysis. (88 logical files.)
- **Tilted 24-site investigation**: Spectra and MES calculations on the compact geometry. (77 logical files.)
- **32-site investigation**: Ground-state and adjacent-charge spectra, local and entanglement observables. (53 logical files.)
- **Additional cuts and modular data**: Additional cuts and sensitivity of the three-cut extraction, preserving all 40 retained branches across the study. (31 logical files.)
- **Remaining retained inputs and support**: Additional retained scientific inputs, inventories and reader support. (3 logical files.)

[File manifest](manifests/spin1-honeycomb-semion-v1.files.json), [stage-to-artifact links](manifests/spin1-honeycomb-semion-v1.trajectory.json), [file checksums](manifests/spin1-honeycomb-semion-v1.checksums.json).

Identical payloads are stored once and their logical paths are restored for
replay. Original and exported digests and export changes are recorded per file.

## Execution and earlier publication

Retained research-process starts range from `2026-10-28T17:22:17.133Z` to `2026-11-03T22:47:19.594Z` (55 event anchors). These are process start timestamps, not a continuous calculation interval.

File digests identify the retained source versions. Earlier publication
commits are listed separately below.

- [`4d903fe04`](https://github.com/TanTsiChen/autoTQFT/commit/4d903fe04): Model and numerical results.
- [`cadff7a92`](https://github.com/TanTsiChen/autoTQFT/commit/cadff7a92): Reader update replaying all retained three-cut alternatives.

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

[Download spin1-honeycomb-semion-v1.zip](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-model-data-v1/spin1-honeycomb-semion-v1.zip) (2,410,393 bytes).

SHA-256: `76ffdb94e96544eca559e7204e67e488cf2fe41d7dfc74cc455372515871f8b0`.

Agent research records, calculation scripts, data and recorded numerical reductions supporting the manuscript.
