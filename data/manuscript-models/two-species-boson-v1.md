# Two-species sparse-contact bosons

Manuscript: SI J. Release: [v1](https://github.com/TanTsiChen/autoTQFT/releases/tag/manuscript-model-data-v1).

Physical model and geometry, finite spectra and bounds, local observables, species-resolved Chern calculations and three-cut MES extraction.

Finite spectra and response data for a joint two-species Hall candidate. Some response overlaps use legal trial subspaces with a full-rank projection argument; they are not all direct exact ground-state vectors.

## Scientific research stages

- **Manuscript calculations**: Model definitions, geometry, raw overlap data and the validated Chern/MES reader. (120 logical files.)
- **Square-torus response**: Finite spectra and species-resolved response on the square geometry. (36 logical files.)
- **Oblique-torus investigation**: Independent finite geometry and its spectral/response results. (36 logical files.)
- **Trial-subspace and bounds checks**: Physical hard-core constraints, trial subspace overlaps and spectral bounds. (26 logical files.)
- **MES and modular data**: Three cuts, alternative orderings and retained modular-data sensitivity. (56 logical files.)
- **Other retained numerical investigations**: Additional numerical and comparison artifacts from the same scientific study; not outer coordination records. (232 logical files.)

[File manifest](manifests/two-species-boson-v1.files.json), [stage-to-artifact links](manifests/two-species-boson-v1.trajectory.json), [file checksums](manifests/two-species-boson-v1.checksums.json).

Identical payloads are stored once and their logical paths are restored for
replay. Original and exported digests and export changes are recorded per file.

## Execution and earlier publication

Retained research-process starts range from `2026-12-18T15:21:57.333Z` to `2026-12-18T19:48:46.835Z` (26 event anchors). These are process start timestamps, not a continuous calculation interval.

File digests identify the retained source versions. Earlier publication
commits are listed separately below.

- [`07aa35e2ad1ea04f434b16cc990511195e95647c`](https://github.com/TanTsiChen/autoTQFT/commit/07aa35e2ad1ea04f434b16cc990511195e95647c): Shared modular-data helper code only. This is not prior publication of this model study.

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

[Download two-species-boson-v1.zip](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-model-data-v1/two-species-boson-v1.zip) (2,629,858 bytes).

SHA-256: `f1c72f3dd598cb66d4f5c2a01fe3512cd5ecda0e93e44cce061fb0b47b591a99`.

Agent research records, calculation scripts, data and recorded numerical reductions supporting the manuscript.
