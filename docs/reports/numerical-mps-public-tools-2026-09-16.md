# Finite MPS in the numerical research tools

This unit connects the qualified finite TeNPy method and cost estimate to the
existing numerical study. It follows `3b02c202`; local evidence uses work key
`numerical-mps-public-jNUZU016`. It does not qualify an autonomous research
episode or a complete C-managed DMRG lifecycle.

## Supported path

The existing `plan` operation accepts `method: "dmrg"`, explicit native bond
and sweep settings, a product-start seed and the qualified additive/parity
sector. It plans tensor and solver workspace against the research memory
allocation; ED's full-vector dimension limit is not a DMRG limit. `auto` keeps
its existing ED meaning. Unsupported method settings, unavailable optional
runtime and an insufficient allocation retain distinct outcomes.

The existing `run` and computation entrypoint call standard finite two-site
TeNPy DMRG. They retain the native HDF5 state, variational energy, sweep and
truncation diagnostics, canonical-form diagnostic and ordered-prefix entropies.
Native metadata is converted to ordinary JSON, including native truncation
records and undefined first-sweep deltas. Physical arrays remain double
precision. Persistence precedes summary generation, so a later metadata failure
does not discard the returned state.

The state is transported by the existing binary history mechanism, outside the
text catalogue. Completed-result reopening checks the original physical plan,
sector, artifact and variational scope without rerunning DMRG or importing
TeNPy. It does not promote native sweep stability to ground-state correctness.
ED spectral-prefix, GSD/gap scaling and sector-coverage operations explicitly
refuse a single variational MPS. No fake one-level ED spectrum is created.

The existing numerical source closure includes the MPS method. A focused
control copies precisely that closure, executes its ordinary computation CLI,
checks initialization/sweep progress, saves the state, and reopens the completed
computation. This validates the compute producer required by C; it is not an
actual C submission, monitor or collection test. Per-job library thread
allocation and C's existing review semantics are unchanged.

## Validation and remaining boundary

The 21 existing/new MPS controls pass in 20.129 s. A subsequent adverse reader
and post-persistence failure control passes in 0.744 s. The public controls
include matched small ED, memory feasibility independent of the ED dimension
cap, binary history, exact computation source closure and signed/undefined
native progress values. These are developer tests, not autonomous scientific
decisions.

The affected ED and study-history run has 102 passing tests and two execution
connection failures caused by missing `psutil` in the optional MPS environment.
Both pass in the complete gate environment (1.381 s wrapper elapsed). Original
failed logs remain retained. No production change or mock hides that missing
dependency. Actual DSH parameter-schema admission initially refuses a union
`type` spelling; the equivalent supported `oneOf` spelling passes alongside
the pinned TypeScript build in source snapshot `source-02`.

The earlier ordinary G0/G1 attempt remains environment-blocked by denied
Julia process inspection. Native PETSc regression and actual C lifecycle
qualification remain separately pending under their recorded host-query
restrictions. No runtime or gate bypass is used.

Next connect retained-MPS refinements and selected contractions through these
same tools, then qualify informative ED/DMRG experiment choices and calibrated
stopping through the ordinary numerical research role. Fixed-bond convergence
and finite-size analysis remain distinct. Arbitrary-region TEE, MPS MES and
physical S/T extraction are separate later measurement capabilities.
