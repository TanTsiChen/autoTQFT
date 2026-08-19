# Monitoring Contract

Monitor a local process or scheduler job until it reaches a terminal state.
Review exit status, structured events, progress counters, convergence or
residual evidence, warnings, standard output, and standard error. Submission
or scheduler completion is not artifact completion.

Logs append and flush bounded structured events. Shared work is labelled as
shared rather than assigned invented per-state timings. Raw scheduler or
runtime diagnostics that contain machine identity remain under ignored local
resource diagnostics; run logs retain a sanitized summary and a
repository-relative diagnostic reference.

On failure, preserve evidence before changing code or configuration. A repair
restarts at the earliest affected lifecycle gate and repeats smoke whenever
source, environment, or numerical semantics changed.
