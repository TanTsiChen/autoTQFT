# Retained MPS energy variance: execution handoff

Full-chain scientific research on `40ce4951` exposed an execution gap:
`energy_variance` was supported only as a synchronous measurement. Its native
double-MPO contraction on the retained 3x3 S3 candidate had already spent
more than twenty minutes inside the research worker when this repair was
qualified. This is an execution-lifetime problem, not evidence that the
Hamiltonian, returned state or variance formula is wrong.

Implementation `5bb170ce` makes the existing measurement available through
`estimate_measurement` and `submit(measurement=...)`. It is ready for numerical
owner review. Integration into the running full-chain source and publication
remain separate steps. The original variance computation is left unchanged
and subsequently returns 1.6262524123049416 in 3,212.448 s, with residual-norm
estimate 1.275246020305471. The numerical role subsequently freezes its
seven-solve/eight-measurement initial analysis; separate target comparison and
lattice feedback are still in progress.

## Minimal change and ownership

The numerical agent chose the variance diagnostic after a warm chi8 continuation
and two chi16 trials of the unchanged Hamiltonian. Both chi16 trials were
natively sweep-stable, but their energies differed. That observation motivates
further precision research; it does not identify a ground manifold or a gap.
Neither the developer nor the lattice proposer prescribed the diagnostic.

The previous preflight had an explicit native measurement allowlist that
excluded variance and instructed callers to measure it directly. The same
public request against the original saved state reproduces that refusal on
`40ce4951`. A first external control driver expected `ValueError`, while the
public worker correctly wraps it as `WorkerRefused`; the uncaught control log
is retained. It is the expected capability refusal, not a passing driver or a
scientific computation failure.

The repair reuses the existing retained-source inventory, C measurement job,
collection, history, original-byte checks and numerical result writer. No
solver, formula, contraction algorithm, physical contract, scheduler or new
state namespace is introduced. The original native variance still preserves
signed roundoff, normalization, explicit scalar-energy origins, double
precision and its limited diagnostic interpretation.

The former in-function workspace calculation now has one shared owner for
planning and execution. Planning compiles the same physical MPO with its exact
scalar offset removed and combines it with retained bond/dtype metadata. It
does not deserialize a state or calculate a moment. Compilation retains its
existing progress and cost; there is no new persisted MPO or compiler cache.
Execution additionally exposes entry and return around the expensive centered
second-moment call. Inner native contraction progress remains unavailable.

The numerical agent can submit a potentially long variance contraction,
inspect its existing C job, and reconnect without keeping the inference
connection alive. Small synchronous controls remain supported. Lightweight
correlation analysis and saved-matrix postprocessing acquire no new admission
step or resource quota. Estimates remain planning information, not scientific
decisions or automatic termination thresholds.

## Qualification

Evidence is retained in
`WORK/lattice-post60-research-rk4fnv9y/variance-repair`.

| Check | Result and scope |
| --- | --- |
| Three focused controls | Pass in 6.863 s. Includes all seven local-space families with real/complex actions for the original variance calculation, planning without state contractions, and actual persistent execution. |
| Complete affected native/job/shared-consumer suites | All 292 tests pass on `5bb170ce` in 169.945 s; driver elapsed 170.804 s, peak child RSS 425,361,408 bytes. |
| Durable numerical measurement | A non-eigenstate finite MPS gives the same nonzero variance through synchronous and detached execution. Collection in a fresh worker preserves original state/source attribution and second-moment progress. |
| Retained-history measurement | The same saved state remains measurable in a fresh zero-solve-slot study; no new solve or alteration of its original bytes. |
| Original S3 public preflight | Passes on `5bb170ce` in 34.868 s, peak RSS 409,059,328 bytes. State loading, expectation and variance contractions are prohibited in the receiving process. |
| Original input preservation | All five selected task files, 37,832,291 bytes, remain unchanged. The preflight estimates 17,093,760,591 bytes; this is not an observed contraction peak. |
| Current-episode receiving on `2f9d4f53` | Three completed inner MPS computations and the completed lattice feedback reopen in 2.612 s with launches and state loading prohibited. All 2,390 selected files, 676,633,847 bytes, remain unchanged. Original pilot history and current spectra retain separate resource names. This check preceded completion of the outer numerical study and next independent construction check. |

The actual S3 preflight is a consumer check, not a second variance computation.
It does not justify rerunning the existing long contraction to qualify a new
transport route. The small persistent tests exercise that route using the same
production numerical implementation. Final-head ordinary G0/G1 and scientific
E2E receiving remain part of the joint publication work.

## Numerical owner review

Review the shared variance estimate and original-state/collection behavior,
and retain any further measured cost or native-progress limitations separately.
The actual S3 variance also exposes a method-cost issue: its native contraction
takes 3,178.955 s, after about 33.5 s of MPO compilation, whereas the three
preceding native solves completed in about 58, 99 and 103 seconds. The compiled
native helpers are available. A contemporaneous worker RSS sample was about
3.6 GB; that sample is not a measured contraction peak and is distinct from
the roughly 17.1 GB conservative forecast. Thus this observation motivates
review of contraction work, not a lower memory quota, a deadline or another
state solve.
Any numerical-method improvement belongs to the numerical owner and must
preserve the same original state, physical Hamiltonian and signed diagnostic.
The present repair changes execution lifetime only.

The returned variance is above its reported heuristic roundoff indicator
0.009977991497834737. The numerical role explicitly uses that result to reject
the inference that the chi8 plateau establishes eigenstate accuracy, then
continues with chi32 refinements, a separate initialization and tighter native
effort/precision settings. It does not repeat the costly variance solely to
exercise this new execution route. Its best retained energy is
3.5930726046355446 at chi32; branch, truncation and ground-space uncertainties
remain explicit. Its own next questions include testing a possible conserved
plaquette-operator trapping mechanism. That is a proposed hypothesis, not an
established conservation law or an instruction to add a model-specific solver.
These recorded decisions show actual tool use, not a completed phase assessment.

The complete scientific E2E should assess how the returned numerical evidence
changes the lattice proposer's next decision. A native stable flag, a small
variance or this execution repair alone establishes no ground-state accuracy,
spectral coverage, thermodynamic gap or TQFT.
