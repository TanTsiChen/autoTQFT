# Research host continuation

A pending research invocation needs a next caller even when no calculation
has been submitted or its output is quiet. Previously, a normal return could
leave research idle indefinitely or be confused with a completed assessment.

The existing host now distinguishes explicit pause, delivery, interruption and
unavailability. `research_pause(reason, review_after_seconds)` records the next
attention time; `Host.episode()` re-enters the same workspace. `--once` leaves
that responsibility with an external caller. Waiting does not require model
inference. Accepted calculations retain their independent execution lifetime.

The agent chooses scientific actions and the review interval. The host keeps
one caller, preserves current terminal diagnostics and invokes research again.
C executes commands; it does not decide when research is complete. A file
descriptor lock also covers a surviving inference child, without being inherited
by C commands. Explicit interruption does not trigger automatic resumption.

Retained-file reads and delivery require only their own inputs, not a retired
execution pool or original runtime. Execution inspection and submission still
require their execution dependencies. No scientific schema or solver changes.

## Qualification scope

The original repair was qualified with 29 Python host/invocation controls,
eight real file/C controls, five native DSH/C/host compositions, three
TypeScript controls and compilation. The actual inference adapter's SIGTERM
behavior is exercised as well as pause, ordinary return and transport failure.
An anonymous small physical study also completed pause, timed re-entry,
original-job reuse, scientific delivery and separate feedback. Its retained
arrays were independently checked. That study used a qualified SciPy fallback
after native-runtime discovery failed; it qualifies continuation, not SLEPc.

The split publication repeats all 42 affected Python controls, three
TypeScript controls and compilation successfully on the public research-host
base. Original trajectories and complete logs remain in the local work units
`WORK/numerical-host-continuation-20261010-yp3nhw1i` and
`WORK/numerical-split-delivery-20261010-K9fMU0`. No private account, endpoint,
runtime prefix or deployment selection is a repository default.

This is a host repair, not six-model scientific acceptance or a numerical
release. Pending studies and their original scientific products are unchanged.
