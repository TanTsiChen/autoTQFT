# Explicit DMRG stopping and retained-state entropy

The numerical role could previously request a C `stop` only after the whole
DMRG stage. `cancel` could interrupt the owned process, but could not promise
a saved current MPS. A long call therefore had no supported way to act on an
explicit scientific stopping decision and retain its latest completed
candidate. This increment connects the existing stop request to TeNPy 1.1.1's
public `stopping_criterion`; the native engine still owns every iteration and
its ordinary cleanup. No eigensolver, live parameter controller or automatic
time/memory stopping policy is introduced.

## Execution and scientific scope

C supplies one optional per-job signal after accepting an explicit stop.
Finite DMRG checks it after a completed native iteration; initialization and
an active iteration finish first, and `N_sweeps_check` still determines the
native check interval. It returns and saves the resulting variational MPS.
The result records `explicit_stop_at_native_checkpoint` separately from native
sweep stability. The original numerical options are retained.

The existing study collection, reconnection and warm-start interfaces consume
that result. A later job has its own signal. Other workers keep whole-stage
stopping. C acknowledges a completed boundary, including a successfully
finished final stage; that acknowledgement alone does not claim an early
native return. An unavailable optional signal leaves the accepted stage stop
in place and is retried. Cancellation continues to promise no retained MPS.

This capability does not choose when a scientific calculation should stop.
It does not certify a ground state, ordered spectrum, accurate observable or
topological phase, and does not change the unresolved `max_sweeps` policy.

## Matched native and exact-state controls

The original Hu-model 4x2-cell hard-core-boson, N=4 study supplies its existing
complete ED frame and retained chi=32 MPS. No new full diagonalization or
copied source state is needed. Matched chi=64 two-sweep ordinary and explicit
returns have identical energies, overlap magnitude one, and identical finite
KP subtraction. Saving, reopening and equal warm continuations also agree
exactly. The production callback control takes 32.56 seconds with a process
peak of about 278 MB, using four configured library threads.

The finite subtraction is 0.0249781848768571 nats; its microscopic regions do
not establish bulk TEE. Distances from the returned state to the first one-
and two-column ED spans are approximately 0.03228 and 0.0005754; the matched
continuation retains nonzero discrepancies. Stopping preserves this evidence,
rather than promoting the candidate to a qualified ground state. TeNPy's
strict `sweeps > max_sweeps` convention makes `max_sweeps=1` execute two sweeps
in this control; the adapter does not reinterpret that option.

A separate six-site complex spin-half control exposed a pre-existing
measurement defect. With chi=2 and an active density-matrix mixer, both
ordinary and explicit two-sweep returns can be noncanonical. TeNPy's native
cleanup removes matrix-valued bond factors but skips its final canonicalizer
while the mixer remains active. Stored bond values then need not be physical
Schmidt values. Compared with SVD of the complete normalized 64-component
ket, prefix entropy errors reached 0.04469 nats without orthogonality
constraints and 0.16505 nats with an excluded ground-state MPS. Physical
energies still agreed within 2.94e-14. Agreement between the two stopping
routes alone would not have detected this shared defect.

`MPSResult.bond_entanglement` now applies native finite QR/SVD to a copy before
reading the Schmidt spectrum, retaining all nonzero singular values. This
also serves historical MPS archives without rewriting them or changing their
native gauge, norm or convergence diagnostics. Independent exact-ket controls
check every prefix spectrum and entropy within 2e-12, energy within 1e-11,
unchanged source tensors/bond factors, and unchanged saved bytes after reload.
Existing arbitrary-region entropy measurements already canonicalize their
working copies; this defect does not by itself invalidate their results.
The existing result and native decomposition workspace estimates cover the
copy and QR/SVD; no new resource admission gate is introduced.

## Validation and lifecycle

The first 430 affected tests passed before the additional active-mixer probe;
they did not establish correctness of that uncovered variant. The final
affected regression passes all 431 tests in 237.61 seconds, with a 427.94 MB
process peak and unchanged source during execution. The six new focused
controls pass, including the independently checked active-mixer case.
Source lifecycle, scientific-reference checks and all 20 privacy self-tests
pass. Actual C controls cover stop acceptance, retained output, reconnection,
measurement and warm continuation, alongside ordinary final-stage completion,
an unavailable optional signal and the absence of estimate-triggered stops.

Evidence and replay drivers are retained at
`WORK/numerical-dmrg-safe-stop-7jomkbjm`. Development uses the combined local
receiving baseline `2b2ce200` and its existing qualified native environment.
The work unit retains source patches, original failed probe instrumentation,
corrected comparisons and test logs. Temporary output states are removed;
original scientific inputs remain unchanged. No environment, independent
source copy or new general-model campaign was created for these controls.

Active general research uses its existing frozen sources. This development
increment does not retroactively qualify those roles' use of the new stopping
capability, nor close the pending general-task transfer or combined ordinary
gate. No remote publication is part of this work unit.
