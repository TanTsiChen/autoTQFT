# proposals/ — the agent inbox (non-canonical by design)

**Audience:** anyone reading agent-emitted candidates
**Status:** active surface of the agent system (docs/design/agent-system.md)
**Purpose:** the one repo tree agents write freely; nothing here is a result

This tree receives contract documents emitted by agent sessions (the proposer profile's
`writable` tree): each artifact sits next to its `*.run.json` manifest (`agent-run@v1`:
task, kind, profile, backend, model, content hashes, verdict, adjudicator).  An artifact
lands here only after its kind's MECHANICAL adjudicator accepted it
(`prototype/lattice_contracts.py` for `lattice_models/`,
`prototype/report_contracts.py` for `audits/` — advisory-only reports), but acceptance
means contract-valid, not true, not realized, not canonical.

Deliberately OUTSIDE the guarded data path: promotion into canonical trees (kb/, rings/,
fixtures/) is a separate downstream, guarded step that the agent loop never performs.
Full session transcripts are machine-local (`$AUTOTQFT_WORK/agent_runs/<run_id>/`),
recorded-not-replayed; manifests carry run ids and repo-relative paths only.
