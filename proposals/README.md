# proposals/ — the agent inbox (non-canonical by design)

**Audience:** anyone reading agent-emitted candidates
**Status:** active surface of the agent system (docs/design/agent-system.md)
**Purpose:** the one repo tree agents write freely; nothing here is a result

This tree receives contract documents emitted by agent sessions (the proposer profile's
`writable` tree): each artifact sits next to its `*.run.json` manifest (`agent-run@v1`:
task, kind, profile, backend, model, content hashes, verdict, adjudicator).  An artifact
lands here only after its kind's MECHANICAL adjudicator accepted it
(`prototype/lattice_contracts.py` for `lattice_models/`,
`prototype/report_contracts.py` for `audits/` — advisory-only reports;
for `ops/` — verb-kind artifacts from campaign-retry-wave / harvest-validate /
wall-digest (`harness/system/agent_system.py`), zero LLM: the artifact is the committed
verb's structured doc and the adjudicator recorded in the manifest is the verb's own
mechanical postcondition — registry pid-live after `campaign resume`; coverage_audit
green + kb/events.jsonl seq contiguity; wall_digest's named-wall attribution), but
acceptance means contract-valid (or postcondition-met), not true, not realized, not
canonical.

Deliberately OUTSIDE the guarded data path: promotion into canonical trees (kb/, rings/,
fixtures/) is a separate downstream, guarded step that the agent loop never performs.
Full session transcripts are machine-local (`$AUTOTQFT_WORK/agent_runs/<run_id>/`),
recorded-not-replayed; manifests carry run ids and repo-relative paths only.
