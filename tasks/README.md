# tasks/ — the machine-readable coordination ledger

**Status:** operative; this is the repository's execution-state ledger and
implements the minimal `TaskStateRecord` form registered in
[core model](../docs/CORE_MODEL.md) §4. It is not the future authoritative
released-science ledger or its one-time genesis.

## Files

- **`ledger.jsonl`** — append-only task events (`create` / `state` / `note`), written ONLY
  through [`scripts/task_ledger.py`](../scripts/task_ledger.py) (the PreToolUse guard hook
  blocks hand edits). States and maintenance rules are STATUS.md's, mechanized: ids never
  reused, `done` requires evidence, `blocked` records its blocker, `superseded` records its
  successor, nothing is deleted.
- **`checkpoint.json`** — the lightweight resumable checkpoint of
  [Project Continuity](../PROJECT_CONTINUITY.md) ("Lightweight resumable checkpoint"): the
  ONE in-flight multi-step task's completed/remaining obligations and base commit, so a fresh
  session resumes from durable state. Mutable scratch — overwrite freely, `null` it when the
  work lands. Authoritative only until reconciled into the ledger/STATUS.

## Session protocol

Boot: `python3 scripts/task_ledger.py show` + read `checkpoint.json`.
During work: `set <id> in_progress` when starting, `note` for material findings.
Before ending a session mid-task: update `checkpoint.json`.
Closing: `set <id> done --evidence "<commit/artifact/test>"`.

docs/ROADMAP.md is the human coordination view (STATUS.md retains phase history); if this
ledger and those disagree, reconcile there (the ledger records execution state, not
scientific verdicts).

A broad task ID does not make all of its subpropositions universal blockers.
ROADMAP section 5 classifies work by the selected discovery, family, census,
external-union, or genesis claim. Preserve every open ledger item, but execute
it as a hard prerequisite only when the selected claim contains its proof
denominator.

The current theory program has parallel primary lanes. `T-EXT-OBJECT` completes
the scientific content and successor profiles of all three external databases
and validates the database-answer-blind product against them. `T-DISCOVERY`
now deploys and scales exact-verified category search and equivalence without
waiting for that terminal benchmark; each candidate receives only its closed
claims. `T-LIT-KNOWLEDGE` likewise develops the essential
open-literature proposal/theorem knowledge plane in parallel without receiving
verdict authority or becoming a per-candidate gate. Exact external rows remain
unavailable to proposers. Both the benchmark and a real
`THREE_DATABASE_UNMATCHED` discovery remain required for Stage-I activation.
Search-origin display tags are optional metadata, not a task or admission
gate. Test and independent-evidence work is selected by proposition and
dependency impact rather than appended to every candidate.

Accepted ADR 0052 now fixes the implementation boundary: new search/control
code is Python-first, selected native exact engines cross narrow adapters, and
solver migration precedes the canonical verifier.  The active finite-symmetry
vertical is grouped under `prototype/search/`; the first v2 proposal consumer
uses `prototype/backends/julia_process.py` only for configured Julia command
construction and passes its real-runtime differential.  Further consumer
cutovers remain proposition-scoped.  This changes no task's scientific state
or authority.

The immediate `T-DISCOVERY` subloop follows
[ADR 0051](../docs/decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md):
replaceable answer-blind proposals, cheap exact filters, deterministic
exactification/materialization, complete exact asserted data, one canonical
exact verifier, and exact internal identity/equivalence before retention. The
first braided pilots require complete `N/F/R`. Proposal method is orthogonal
to category versus symmetry coordinates; no permanent LLM fraction is a task
invariant. Long A1, `R4_005`, Z5, and external benchmark computations retain
their own ledger evidence but do not serialize development of this loop.

The first real-model pointed-`V4` input boundary is now code-complete at exact
commit `aad50c27`. One tool-free response selects four frozen-stratum matrix
codes; a strict `openai-compat` manifest bridge materializes those four slots
beside four deterministic controls and routes both arms through the existing
complete constructor, ordinary verifier, logical replay, and SP2 identity.
Terminal slots retain complete exact `N/F/R`, while duplicates remain in the
proposal denominator. Fake execution is hermetic transport evidence only.
The real response and 4+4 runtime observation remain pending external model
configuration and do not block deterministic or other symmetry work.

The immediate fixed-denominator node is no longer campaign-framework design.
The complete 32-point pointed-`V4` constructor, canonical-verifier controls,
shared bridge route, and conservative terminal campaign owner are implemented
and focused-tested.  Every execution consumes only an exact clean commit that
passes the claim-scoped development gate.  The first one-member
observability preflight failed closed
before any member or terminal document was published because its wrapper
violated the bridge's safe-relative source-path contract.  The fixed relative
`CANDIDATE.json` call is regression-tested; the old zero-member root is
preserved as operational evidence but is not reusable.  A clean preflight at
exact commit `785b4611` returned one complete publicly reopenable member.  The
same fixed campaign then returned zero, published `RESULT`, `PARTITION`, and
root-last `COMPLETE`, and deeply publicly reopened all 32 complete
presentations.  The selected labelled stratum has zero unresolved members,
ten exact SP2 classes of sizes `1/3/3/6/3/3/3/6/1/3`, and 22 duplicate
presentations.  The frozen review records `10/32` selected-cover identity
yield, `22/32` duplicate presentations, and the measured per-member and
retained-outcome phase costs.  It selects the already frozen, unopened
source-blind `Z14+14` cyclic near-group target as the next discovery-oriented
stratum, behind completion of the smaller `Z5+5` mechanical
compile/verify/equivalence calibration and a separately frozen Z14 execution
budget.  The absent real clean-context LLM arm blocks method comparison, not
deterministic development.  The terminal V4 campaign is not a resume input,
and the result is not ten new categories, a global census, external novelty,
admission, release, writer, or product authority.  The detailed evidence and
opening gate are in the
[calibration review](../docs/reports/pointed-v4-terminal-calibration-and-next-stratum-selection-2026-08-27.md).
The preselected Z5 survivor-1-versus-10 run at exact commit `e6b475d7`
contains a dual-basis-replayed exact permutation-gauge witness, but its producer
mislabeled the structured route as direct.  Current replay rejects that
artifact, so it is not an eligible category-v2/planner edge and was not edited.
Exact clean commit `f43d2c19` has now generated corrected root
`cyclic-near-group-seed-survivor-equivalence-sha256-0726aa6af27a9fbfc7e908d3d0f6f0c83abc4314dcda706272792f2f86d24973`;
a fresh proved-parent replay emitted terminal category-v2 pair disposition
`CPD22-sha256-f4ec5c8b15ce8ed2447f15553a00aea1b8ec6997c7ca993ce535e2e3dba23c8b`
without repeating C1--C5.  Its full safe-copy replay suite passed `168/168` in
`5m14.7s` with exit status zero.  This leaves the selected quotient and
distinct-category count open.  See the
[focused pair review](../docs/reports/z5-permutation-gauge-equivalence-optimization-2026-08-27.md).

All ten Z5 presentations now have complete current-reopened positive verifier
roots.  The survivor-4 and survivor-7 immutable runs at exact commit
`35d5392d` returned zero with `61,250/61,250` matrix pentagon predicates.  A
clean-`409efdeb` production planner call reopened the full frozen inventory,
freshly replayed the corrected 1-versus-10 edge, returned `PAIR_REQUIRED`
without a partition, and selected survivor 10 versus survivor 7 next.  This
closes object verification, not the selected equivalence partition or a
distinct-category count.  See the
[complete-inventory review](../docs/reports/z5-complete-verification-inventory-and-next-pair-2026-08-28.md).

The production Z5 partition entry now enforces the complete denominator.  It
requires all positive roots to bind one byte-identical frozen inventory and to
cover every declared contiguous survivor ordinal with the unchanged exact
coordinate key and a unique comparison subject before the generic planner can
return a pair.  Focused mutation controls pass.  The current real ten-root
call returns survivor 10 versus survivor 7; the earlier generic 10-versus-5
request remains a diagnostic observation, not queued work.

The selected Z14 control surface now has a read-only Python input-binding
owner.  It validates the real frozen bytes, digest, artifact ID, existing
schema, source firewall, six cyclic unit parameters, 36 branches, and
239-per-branch/8,604-total residual denominator, with the Z5 target as a
generic control.  It invokes no backend and does not replace Julia's exact
re-derivation.  ADR 0052 is accepted and the first unrelated v2 consumer is
qualified, but the selected Z14 consumer, Z5 opening gate, and frozen
execution budget all remain open.

The repository-wide architecture inventory now has an AST-level v2 boundary
view without granting migration authority.  At exact analyzed revision
`1b549b45`, it resolves 349 Python standard-library process callsites in 187
files; 93 visibly carry a Julia or `.jl` command token and 256 remain backend-
unresolved at the callsite.  Runtime reachability and proposition ownership
remain unproved.  Neither this refinement nor the older 147-file lexical
signal is a cutover denominator; accepted ADR 0052 still requires each
migration to remain consumer-specific and independently qualified.

The future-run observability boundary is now typed without changing those
gates.  The shared exact-verifier callback exposes elapsed nanoseconds, and the
existing watcher can opt into whole/trailing-half/trailing-quarter summaries
for finite denominators.  The summaries are observational projections under
possibly nonuniform unit cost, not scientific events, liveness evidence,
resume inputs, or permission to modify existing immutable Z5/A1 attempts.

The first complete-inventory Z5 pair is now actively comparing survivor 10
with survivor 7 at immutable commit `e535c8e6`.  Its positive replay routes
missed and the complete route exposed coefficient-home construction—not
Singular—as the next coarse black box.  Exact commit `708c2fbd` removes
duplicate QQBar `minpoly` work before field construction and reports timed
unique-value, cyclotomic, primitive containment/candidate/merge, preimage, and
descriptor stages.  Successor `4b2a6c48` reuses those classified minimal
polynomials only inside the same coefficient-home call, without changing
first-occurrence order, exact-equality admission, primitive-coefficient order,
or descriptor semantics.  Successor `42f42fe0` separately observes candidate
scaling, candidate addition, generator/value minimal polynomials, number-field
construction, field factorization, and exact embedding matching.  Focused
gates and the full immutable Python-plus-Julia matrix-equivalence battery pass.
On the same 2,994 real coordinate values the older isolated observation
retained 66 exact unique values and reached primitive merge 44/63.  A bounded
read-only process sample found all 82 captured main-thread stacks in QQBar
binary arithmetic over FLINT polynomial factorization while that candidate
had not returned, strongly locating the current hour-scale wall in candidate-
root arithmetic.  It neither proves convergence nor a general backend limit.
The unchanged production attempt and isolated observation remain nonterminal
and are not resume inputs or pair verdicts; no real-input speedup is claimed,
and no third identical heavy worker starts until the isolated observation
releases its resources.

The relative-field successor is now executable end to end without changing
the default.  Commit `18207c40` owns the read-only construction/replay probe;
`bddda97c` injects that constructor only through the internal proved-parent
pair seam; and `7b1098c0` plus transport-test `eb421937` carry one registered
explicit request through the existing Python snapshot executor and existing
Z5 pair owner.  Real A4 default/relative runs close with the same exact
terminal `DISTINCT` proof.  No real Z5 input has used the route.  When the
older isolated duplicate releases resources, the next same-input experiment
uses this existing owner in a fresh immutable checkout; it does not launch a
third worker now, change the public default, or import partial state.

The disjoint `T-PRODUCT-COMP` mechanism has also advanced without becoming a
search gate. Exact commit `785b4611` rebuilt and publicly reopened the
six-member qualification and 611-artifact package. Two clean product
directories agree at the ADR-0050 semantic scope and P0/P1/P2; each run-local
P3 independently validates one complete generation-one transaction receipt.
P3 equality was observed but is not required. Construction/relation-edge
adequacy, fresh selected-final-tip qualification, out-of-package trust,
immutable activation, and every product authority remain open.

The current additive A1 edge adapter closes only a proposal-record mechanism
inside `T-PRODUCT-COMP`: one live binding can yield a generic Atlas edge claim
whose exact retained closure replays structurally.  It is not an admitted P1
construction edge and supplies no P2 adequacy.  Exact commit `1c906c33` adds a
separate process-local four-edge join that binds the existing independent A1
formula/general-verifier, C6, C7, and typed-closure evidence to the same
finite-manifest members, complete presentations, and F/R SP2 outputs.  It
neither replaces nor admits the proposal claims.  The ordered successors are
evidence-backed scientific admission, complete selected-scope conflict closure
through the existing global edge catalog, P2 adequacy, and only then an
ADR-0050 product projection update.

`checkpoint.json` remains one resumable checkpoint for the primary in-flight
scientific lane; it is not a serialization lock on every safe parallel task.
The task ledger and the
[theory-side development execution plan](../docs/design/theory-development-execution-plan.md)
track the parallel category-discover, symmetry common-trunk, source-owned
benchmark, and harness/performance workstreams. A long test binds one exact
commit in an isolated worktree while disjoint implementation or documentation
continues elsewhere; its PASS never transfers to changed dependency bytes.
