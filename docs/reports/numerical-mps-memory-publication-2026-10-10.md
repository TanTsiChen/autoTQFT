# Memory requirements for selected native MPS operations

This increment publishes `mps_memory` separately from native solving,
measurements and C. It changes requirement estimation, not the Hamiltonian,
solver, state, numerical tolerance or physical interpretation. Its scientific
source is `462eb7b83` and its native allocation derivation uses TeNPy 1.1.1.

The caller supplies the actual operation and options. The estimator reads
charge/shape metadata, follows native array ownership and queries native LAPACK
workspace; it does not contract tensors or run a trial decomposition. A retained
HDF5 input query reads the small metadata and accounts for loading/preparation,
without decoding or hashing all tensor payloads.

## Current accounting boundary

For a selected operation, the process estimate is a fixed runtime allowance
plus the largest simultaneous resident/cache/workspace total, with the stated
allocator allowance. Mutually exclusive phase peaks are not added. C consumes
the returned complete requirement unchanged and does not add another margin,
estimate physics or continually reduce a running request from observed RSS.
Later solving, refinement and measurement are new caller-selected commands.

The native solve accounting distinguishes local eigensolving/decomposition,
environment update, post-update truncation energy and final preparation.
Position-specific caches are paired with the workspace at that same position.
The accounting includes transient owners: cache eviction need not release a
tensor; environment updates can retain old and new central-cut tensors, and
previous local theta/U/VH values can survive into the next update. Native
Lanczos cache, reconstruction buffers and orthogonality references are counted
from the selected options. Contiguous block views need no imaginary packing
allocation; noncontiguous/native-Python paths retain the required copy bound.

SVD, QR and local Hermitian EVD use actual driver workspace queries with wrapper
arrays counted separately. Charge blocks execute sequentially; retained outputs
remain live. Future variational charge populations use conservative bounds,
including the larger density-matrix-mixer case. Final-state populations are
useful for retrospective attribution, never an advance assumption.

Reorder, entropy and MES forecast their own representation, retained states and
workspace. Identical orders share planning work. A bond-entropy forecast covers
the prepared state's prefixes/suffixes without repeating the forecast for every
bond. There is no completed-solver allocation in a measurement-only operation.
Unsupported forecasting does not make the native scientific operation invalid.

Default runtime allowances are empirical process allowances, separate from
native linear-algebra workspaces. Future charge support, allocator retention
and actual environment behavior limit precision. The comparisons below report
both the unmultiplied value and reasonable redundancy; they are bounded
qualification, not a universal RSS guarantee or a fitted charge distribution.

## Verification and retained evidence

All 28 focused controls passed, exercising actual native allocation paths, metadata-only
reads, selected-stage accounting, charge constraints, mixers, retained
references, decompositions, entropy/reorder/MES composition and planning reuse.
Exact publication commands and logs are retained under
`WORK/numerical-split-delivery-20261010-K9fMU0`.

The original larger-state/native ownership traces and complete-command replay
remain under `WORK/numerical-dmrg-lifetimes-20261009-g8Wps9jf`. The comparison
repair work is `WORK/numerical-comparison-repairs-20261009-m58aj8x0`. Those original
scientific inputs, states, sources and environment records remain with their
existing owners; publication does not duplicate large payloads. The table below
is the retained closeout comparison, not a newly rerun campaign.

## Current closeout comparison

This bounded accounting repair is complete. The current estimates cover the
observed historical peaks below with their existing allowances; the high-bond
forecasts remain materially conservative. This supports continuing scientific
development, not a universal RSS bound or an assertion that every physically
runnable command will be admitted. Unknown future charge populations and the
configured Krylov capacity remain conservative, without fitting them to these
observed trajectories. No new margin or dynamic reservation mechanism is added.

Let B denote the simultaneous-array/workspace bound including any explicitly
counted allocator retention, and R the fixed 512 MiB solve allowance. The
unmultiplied estimate is B + R; the complete estimate is ceil(1.25 B) + R.
R is added once. The historical OS peaks are not replaced by lower replay peaks.
These are 16 E2E/follow-through and focused-control commands, not 16 independent
model studies. Orthogonality constraints do not establish an excited-state index.

| Original command | Historical RSS, GB | B + R, GB | Complete estimate, GB | Complete / RSS |
| --- | ---: | ---: | ---: | ---: |
| 24 sites, bond 512, initial check | 1.437 | 1.611 | 1.879 | 1.31 |
| 24 sites, bond 1,024, warm check | 3.919 | 3.852 | 4.680 | 1.19 |
| 24 sites, bond 1,024, combined continuation | 4.918 | 5.611 | 6.879 | 1.40 |
| 36 sites, bond 256, initial solve | 1.160 | 1.301 | 1.492 | 1.29 |
| 36 sites, bond 512, warm solve | 2.501 | 2.914 | 3.508 | 1.40 |
| 36 sites, bond 512, another initial state | 2.816 | 2.904 | 3.496 | 1.24 |
| 36 sites, bond 512, orthogonality constraint | 2.787 | 3.013 | 3.633 | 1.30 |
| 36 sites, bond 512, constrained continuation | 2.821 | 3.014 | 3.633 | 1.29 |
| 36 sites, bond 1,024, warm solve | 8.787 | 9.391 | 11.605 | 1.32 |
| 36 sites, bond 1,024, combined continuation | 9.132 | 11.827 | 14.649 | 1.60 |
| 36 sites, bond 1,024, orthogonality constraint | 8.507 | 9.664 | 11.946 | 1.40 |
| 36 sites, bond 1,536, warm solve | 12.653 | 19.593 | 24.357 | 1.92 |
| 36 sites, bond 1,536, orthogonality constraint | 13.232 | 20.159 | 25.065 | 1.89 |
| 36 sites, bond 1,536, constrained continuation | 13.729 | 20.283 | 25.219 | 1.84 |
| 36 sites, bond 2,048, cluster continuation | 18.235 | 33.399 | 41.614 | 2.28 |
| 48-site fermion, bond 512, allocation control | 3.415 | 4.417 | 5.387 | 1.58 |

The unmultiplied estimate covers 15/16 peaks; the complete estimate covers
16/16, with median ratio 1.40. The single 67.336 MB shortfall and the large
bond-2,048 overestimate have the retained source/ownership investigations.
In particular, substituting final charge populations gives 19.148 GB before
the percentage allowance for the latter command; that is retrospective
diagnosis, not a usable advance estimate.

The six-model cluster campaign selected ED. For each model, the following
comparison uses its largest measured successful command, with current workspace
formulas applied to the same operations and parameters. ED already includes
the selected native spare, measurement allowance and 256 MiB fixed process
allowance; there is no additional whole-command 1.25 multiplier.

| Model | Historical RSS, GB | Current estimate, GB | Estimate / RSS |
| --- | ---: | ---: | ---: |
| Toric code | 0.541 | 0.785 | 1.45 |
| Honeycomb hard-core boson | 0.476 | 0.696 | 1.46 |
| Checkerboard hard-core boson | 0.715 | 1.012 | 1.41 |
| Honeycomb spinless fermion | 0.761 | 1.343 | 1.77 |
| Ordered Ising | 0.192 | 0.351 | 1.83 |
| Disordered Ising | 0.202 | 0.366 | 1.81 |

Fixed runtime allowance contributes substantially to the ratios for small ED
commands. These six results do not qualify every larger ED or DMRG workload.
The source-bound, unrounded records are `current-historical-comparison.json`
under `WORK/numerical-dmrg-lifetimes-20261009-g8Wps9jf`, and
`memory-recomputed-six-peak-commands.json` under the comparison-repair work root
above. Earlier formula history remains in the retained work record; this table uses
the current formula.

