# proposals/ — the agent inbox (non-canonical by design)

**Audience:** anyone reading agent-emitted candidates
**Status:** active surface of the agent system (docs/design/agent-system.md)
**Purpose:** the one repo tree agents write freely; nothing here is a result

Under [ADR 0051](../docs/decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md),
proposal method is independent of category versus symmetry coordinates. This
inbox may retain partial `N`, ansatzes, model responses, deterministic outputs,
and rejected proposals, but none contributes to complete-category yield. For
the first braided pilots, that numerator begins only after deterministic
complete `N/F/R` materialization, canonical exact verification, and exact
internal identity/equivalence in their owning components.

This tree receives contract documents emitted by agent sessions (the proposer profile's
`writable` tree): each artifact sits next to its `*.run.json` manifest (`agent-run@v1`:
task, kind, profile, backend, model, content hashes, verdict, adjudicator).  An artifact
lands here only after its kind's MECHANICAL adjudicator accepted it
(`prototype/lattice_contracts.py` for `lattice_models/`,
`prototype/report_contracts.py` for `audits/` — advisory-only reports;
`prototype/algorithm_contracts.py` for `algorithms/` — wall-bound advisory
experiment plans with exact fallback and a mandatory falsifier; for `ops/` —
verb-kind artifacts from campaign-retry-wave / campaign-next-wave /
harvest-validate / wall-digest / knife-trial / harvest-commit
(`harness/system/agent_system.py`), zero LLM: the artifact is the committed
verb's structured doc and the adjudicator recorded in the manifest is the verb's own
mechanical postcondition — registry pid-live after `campaign resume`; coverage_audit
green + current residual closure + kb/events.jsonl seq contiguity; wall
attribution; exact twin-gate replay; or staged-set machine attestation), but
acceptance means contract-valid (or postcondition-met), not true, not realized, not
canonical.

Coverage postconditions are claim-scoped. A red legacy/debug-KB audit blocks a
harvest or closure only when that action declares the corresponding complete
record denominator; it does not give an agent authority to weaken the audit or
to block an unrelated finite-family proposal. A green accounting result still
does not establish category validity, completeness, novelty, or product
activation.

`control/` is not a candidate inbox. It records each strategic scheduling
decision as a content-bound `main-agent-state@v1`,
`main-agent-action@v1`, and `main-agent-run@v1` triple. The action selects one
already eligible fingerprint and has no scientific or canonical authority.
Backend error text and raw transcripts remain machine-local; the portable
manifest retains only hashes, registered identities, and the downstream
execution reference. A mechanically generated FIFO fallback uses the same
action contract when the controller output is missing, invalid, or stale.

Deliberately OUTSIDE the guarded data path: committed writers, not proposal
sessions, produce canonical-tree bytes. The loop may locally commit such bytes
only after strict whole-set validation content-binds them and the native
machine-attestation hook proves that every staged blob is covered. It never
pushes.
Full session transcripts are machine-local (`$AUTOTQFT_WORK/agent_runs/<run_id>/`),
recorded-not-replayed; manifests carry run ids and repo-relative paths only.
