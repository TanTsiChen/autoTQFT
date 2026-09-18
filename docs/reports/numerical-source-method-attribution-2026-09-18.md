# Retained numerical method attribution

Reviewed: 2026-09-18.

The full-chain review reproduced a valid P2 defect: a mixed-method ED union
retained the actual contributing column and its precision, but an entropy point
or correlation context still borrowed its first member's method label. This
could label an iterative result as a complete-sector reference. The finding
does not establish a wrong entropy, structure factor, or eigensolver result.

The correction is qualified locally on two deliveries:

| Delivery | Reviewed base | Qualified executable |
| --- | --- | --- |
| Isolated PR #52 source repair | `6b7dece6` | `2295a765` |
| Numerical correlation and measurement reuse | `eea38017` | `54924e6c` |

Review evidence: `WORK/numerical-update-review-n1vra8cj/review.md`.
Correction evidence: `WORK/numerical-method-attribution-n3c6o68m/`.
Owner receiving, remote publication and the final fetched-head E2E remain
separate. No remote PR or original scientific result was modified here.

## Source ownership

New entropy comparisons record `method` in each existing `state_sources` entry,
alongside its original run/column contributions, coefficients, sector and
quality. Only nonzero contributors belong to that selected pure state.
New correlation contexts record `method` in each existing `source_frames`
entry. Original frame coordinates, the selected column/projector and any
coefficient transformation retain their distinct roles. The frame may have
more sources than one selected state actually uses.

The redundant common method field is absent from these new records. There is
no new registry, selector, schema framework, or inferred combined method. A
mixed-method coherent state keeps both actual sources; its quality does not
inherit a single source's accuracy or complete-spectrum status.

Completed readers preserve the recorded layout and values of both older
anchor-based analyses and the newer source-list analyses that still contained
the misleading common method. They reconstruct the historical view for
validation, without changing its bytes or emitting it for fresh work. New
analysis of old measurements uses the corrected per-source attribution.
Changing a new source method, or altering a legacy recorded label, is rejected
even after rebinding the changed file. Reading an old label is not a new
endorsement of that historical attribution.

## Actual controls and receiving

The new public-path controls solve the eight-site complex spinless-fermion
Hamiltonian at fixed particle number used by the reviewer. They combine a
complete momentum-sector reference with an iterative low-energy sector, select
the iterative column, and measure entropy and retained correlations. They
also cover a coherent superposition using both methods, a measured projector,
text-only history, original source coordinates and altered-method negatives.
The original implementations fail the new regressions before the correction.

| Affected consumer suite | Tests | Whole seconds | Peak child RSS, bytes |
| --- | ---: | ---: | ---: |
| Isolated source repair | 225 | 68.906 | 444,481,536 |
| Combined numerical delivery | 238 | 77.738 | 437,403,648 |

Both full suites pass. Their first attempts exposed a test-process issue: an
earlier test had initialized real PETSc, while the new control needed complex
PETSc. The existing runtime correctly refused that mismatch. The two controls
now run in independent native processes and inherit the configured thread
environment. An additional control explicitly initializes real PETSc in the
parent and passes both complex child controls. No production runtime, solver,
Hamiltonian dtype, tolerance or fallback was changed to accommodate a test.
Approximate numerical work remains double precision; thread ceilings are four
and are set before imports.

The original review's 50 files, 683,063 bytes, pass the corrected derived-result
reader with their original common method labels intact. Those probes retained
bound files without finalized worker ledgers, so only a temporary in-memory
read index was assembled; no completed study or new scientific record was
invented for them.

Completed receiving also reopens the original three Hu-model studies and four
numerical-agent episodes with state loading and solving forbidden. All 645
files, 81,421,351 bytes in the combined reader control remain unchanged. This
denominator includes the entire selected run directories, beyond the smaller
numerical-only snapshot used by the preceding measurement-reuse report. The
isolated branch checks its applicable review files and all three Hu studies;
the later correlation episodes are checked on the combined branch.

Frozen ordinary G0/G1 passes on both qualified executables:

| Gate | Whole seconds | Peak child RSS, bytes |
| --- | ---: | ---: |
| Isolated | 347.545 | 2,603,515,904 |
| Combined | 344.919 | 2,605,006,848 |

Workers and passive watchers have ended. Failed initial controls and their
logs remain alongside the successful reruns. No new scientific-agent episode,
phase-identification result, or autonomous-research improvement is claimed.

## Disposition of the other review observations

Parameter paths and Chern grids retain a redundant first-plan selector, with
consistency checks that prevent silent substitution. Removing it is a separate
interface simplification, not part of this reproduced attribution defect.

MPO construction in planning and execution has different owners: planning uses
actual MPO bond dimensions for its cost estimate; execution builds the native
object under the submitted environment and allocation. Their coexistence alone
does not establish redundant work. No general equally useful construction-free
estimate or material slowdown was demonstrated. Retain the conditional cost
follow-up; if planning becomes long, use the existing execution-lifetime policy
rather than adding a scheduler or persistent native-object cache. Metadata-only
warm-start planning remains a separate measured-need opportunity.

Receive the isolated correction first with PR #52's source repair, then receive
the correlation/measurement-cost delivery independently. The shared owner can
then run the agreed E2E on the actual integrated publication candidate. These
developer checks do not replace that receiving or turn conditional follow-ups
into release blockers.
