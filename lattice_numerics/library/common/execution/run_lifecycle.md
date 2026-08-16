# Run Lifecycle

A calculation resolves and snapshots its model, selects workflows and method
components, builds an acyclic artifact plan, resolves implementation and
environment status, generates run-local code when required, validates it,
passes smoke, probes the selected resource, runs production, monitors to a
terminal state, validates typed outputs, and reports limitations.

The smoke and production runs use the same generated source, environment, and
solver semantics. Explicit smoke-only sizes and controls live in a separate
normalized configuration. Any source or semantic change invalidates smoke.

The lifecycle statuses are not scientific verdicts. A run reaches `COMPLETED`
only when every required production artifact exists, its producer terminated
successfully, and all schema, mapping, numerical, parent-hash, and cross-file
validation gates pass.

Raw observable artifacts are sealed before optional benchmark comparison. A
benchmark report is a child of the sealed artifact and never a replacement for
it.
