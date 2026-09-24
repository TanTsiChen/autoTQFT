# Numerical permutation and twist delivery — 2026-09-23

This delivery joins numerical `8f3d98fd` with published main `28413240`
(merged PR #64). The combined executable source is `c5d035ba`. It preserves
the original numerical commits and PR #64's candidate-coordinate error
propagation. Only the two numerical measurement increments and their scoped
release clarification are outgoing; no unpublished theory work is included.

## Delivered behavior

- An explicit native MPS `permutation_max_bond` selects TeNPy's standard
  swap-SVD cap. Omission remains untruncated. Original states, full pre-cap SVD
  workspace, image norms, Grams, leakage and discarded-weight diagnostics remain
  accounted for. Compressed images cannot qualify the requested physical unitary.
- The existing retained-measurement comparison accepts `relative_twists`.
  It compares every original vacuum branch using physical ray correspondence,
  with its own phase-chord tolerance. Action-entry agreement does not replace
  relative-phase accuracy; neither selects an anyon vacuum or forward/inverse
  convention.
- Both routes retain PR #64's coordinate-roundoff estimates. The joined public
  native test uses a candidate Gram condition number above 4,400, performs a real
  truncated swap, and compares two retained generator decompositions. Stable
  relative phases coexist with explicitly approximate images and large discarded
  weight. The same comparison reopens from text-only history without state loads.

The original method evidence remains in the
[compression report](numerical-mps-compression-2026-09-22.md) and
[observable-precision report](numerical-topological-extraction-precision-2026-09-22.md).
The main-side repair remains documented in the
[coordinate receiving report](numerical-coordinate-roundoff-receiving-2026-09-23.md).

## Combined qualification

On clean `c5d035ba`, all **343 affected tests** pass in 155.731 seconds
(156.459 seconds including the test driver). This includes actual native MPS
measurements, seven finite local-space controls, ED comparisons, C job
reconnection/collection and text-history readers. No tests are skipped.

The reused independent direct-vector suite passes all **40 controls**, varying
candidate count, conditioning and physical leakage. Original public action
consumers reopen the checkerboard and honeycomb studies (206 and 175 files):
their unchanged matrix errors are respectively `2.6783793e-5` (passes `1e-4`)
and `1.2564530e-3` (fails `1e-4`).

The original honeycomb relative-twist comparison is independently reconstructed
from the raw complex entries. Its two vacuum-branch errors remain
`0.0035526716993` and `0.0007252686656`; both fail the unchanged `1e-4` goal.
The original 19 selected scientific files remain byte-identical. A mismatched
physical operation is still rejected. The retained agent episode reopens 181
files, preserves all seven current JSON files and three valid report links,
and agrees with the independent final-observable judgment. No states are loaded,
no new solves or physical measurements run during this receiving step.

All five qualification stages pass in 179.697 seconds. Publication additionally
runs the repository's G0/G1 through the native Git pre-push hook on the final
commit; its result is recorded with the PR and external publication log.

The actual earlier numerical-agent episode is reopened, not relaunched. This
checks compatibility of its saved judgment; it does not claim a new autonomous
research result. Original Hu evidence and all precision requirements remain
unchanged. No larger lattice, new eigensolver, scheduler, binding layer or new
topological observable is introduced.

## Source and evidence lifecycle

Evidence is retained under `WORK/numerical-pr64-sync-rri9dp10`: launch metadata,
qualification logs and the integration note, independent comparisons, public receiving outputs
and publication results. Reuse the existing complete numerical runtime recorded
there. Each stage has an independent output in that work unit; computations run
serially with four configured numerical threads and one passive observer.
The clean source remains immutable while a worker consumes it.

The first commit attempt correctly rejected an append-only ledger prefix
conflict. The publication merge was rebuilt with published main as its first
parent; its complete 3,233-event prefix remains byte-identical, and five incoming
numerical events were replayed through the official writer. Both source histories
remain reachable. The ledger check was not changed or bypassed.

Both qualification worker and observer have exited. Removed 21 verified
staging/source copies totaling 17,002,013 bytes: inputs are retained in the
completed public run and source is recoverable from `c5d035ba`. Post-cleanup
public reading still reopens 181 files with existing report links. Original
studies, states, shared runtime and necessary evidence remain intact. No other
session depends on the removed preparation directories.

## Receiving and remaining scope

This closes synchronization and developer qualification of these two increments.
The remote PR is the delivery boundary; independent full-chain receiving and
merge remain separate. It does not close the entire numerical release or claim
accurate Hu T. The next numerical work remains measured S/spin/dimension-to-target
consumption with explicit conventions, followed by the missing useful accuracy,
refinement and stopping decisions in the existing numerical agent. Scientific
correctness and accuracy precede effort optimization; resource estimates remain
concurrency requirements.
