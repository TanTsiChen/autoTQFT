# 0057 — Experimental execution and scoped reuse of model-proposed methods

**Status:** accepted development decision, 2026-09-17, on branch
`issue-45-method-development-loop`; amends ADR 0054 D9 for one bounded
program. No scientific, verifier, identity, release, writer, or product
authority changes.

**Builds on:**
[ADR 0051](0051-complete-category-proposal-portfolio-and-rapid-verified-search.md),
[ADR 0054](0054-dsh-proposal-host-and-plugin-program-contracts.md).

**Requirement:** GitHub issue 45, "Implement an autonomous AI
method-development loop for category/TQFT search".

## Context

ADR 0054 D9 stops a model-proposed program at quarantine: the proposal's
manifest, skill and Python source are written under the run root, nothing is
loaded, and a human moves the proposal into the repository as reviewed
source. That boundary keeps generated code out of trusted source, but it also
makes a method proposal a dead end inside the research loop: the proposer
cannot execute its method, observe how the exact owners judge its output,
revise it, or use a working version again. The recorded `near-group-z3`
proposal demonstrated submission only.

The theory chain admits a new construction only through a family bound in
the single completion table, and the dsh tool roster is fixed at session
start from the worker's `hello`. A generated method therefore cannot become
a constructor, a program or a tool at runtime without breaking the
"no plugin loading" and "no live dependency on claim-scoped source" rules.

## Decisions

### D1 — A generated method's output enters the chain as data, never as a constructor

The theory-owned family `untrusted-presented-scalar-braided-presentation@v1`
(`autotqft.search.presented_scalar`, route
`presented-scalar-passthrough-constructor@v1`) binds one complete scalar
`spec@v3` presentation verbatim together with its method provenance (method
and version identifiers, source and statement digests, origin) and the
exact input the method received. The constructor copies the presentation and
proves nothing. Every presented candidate crosses the unchanged completion
accounting, the qualified exact verifier, SP2 identity and root-last
retention. A `DISPROVED` receipt is a mathematical counterexample to the
method on that input; structural invalidity and a rank above the family
ceiling are refused before a candidate exists and are not statements about
any category.

### D2 — Generated code executes only inside the confined worker backend

The `method-development` program executes a frozen method version through
the existing confined execution backend (macOS Seatbelt: copied inputs, one
declared output file, no network, no child processes, a wall-clock limit, a
sampled memory ceiling, the interpreter's installed packages read-only).
The checkout, retained roots, the worker ledger and the tool roster are
unreachable from generated code; on a platform without the backend the
experiment is the typed nonresult `execution_unavailable`. A worker-side
subprocess without confinement is not an acceptable substitute.

Trusted preprocessing is bounded too: the statement's input schema is a
bounded JSON Schema subset (no references, regular expressions or
composition keywords, bounded depth and size); an emitted presentation is
decoded strictly with a nesting bound and is size-, rank-, table-size- and
exact-literal-bounded (polynomial degree and integer width) before any
coordinate enumeration or exact-literal algebra, and one that carries a
local filesystem path is refused before a candidate exists. The exact
program bytes a version executes (the helper kit and the generated source,
compiled as separate registered modules) are frozen with the version
together with the kit text; the source and kit digests are inside the
version identifier that the retained evidence binds, and a reuse reader
recomposes the program from those frozen bytes, so neither a kit change nor
a replaced program file can silently change what a qualified version runs.

### D3 — Every attempt is retained with a typed class, and feedback is diagnostic

Each experiment records its exact input, sandbox status, elapsed time,
sampled peak memory, bounded output streams (home paths scrubbed) and one
class: `candidate_written`, `derived_obstruction`, `unsupported_input`,
`invalid_output` (with the
missing and unexpected F/R coordinate keys, or a null, duplicate-key or
non-JSON output), `unsupported_output`, `implementation_failure`,
`resource_stop`, `execution_unavailable`, `ingestion_failure` (the worker's
own failure to read an output, retained like any other attempt and blocking
qualification like an invalid output).

`derived_obstruction` is a later addition with one motivation: a method that
derives a contradiction instead of a presentation had nowhere to put it, so it
signalled by raising, and genuine mathematics was retained as
`implementation_failure`. Such a method now returns a bounded
`method-derived-obstruction@v1` document -- a `statement` of what it holds
obstructed, the `equations` it holds responsible, and the `scope` it does not
claim beyond -- which is retained verbatim and shown back through feedback. It
is the proposer's own derivation: it is not a verifier verdict, it never
reaches the exact verifier, and it is never a proof that no completion exists.
It neither blocks nor supports qualification, which continues to rest only on
terminal complete verified identities. Experiment
identifiers come from the directory, so an attempt is never lost or reused.
A candidate's outcome class follows every validation in the shared ledger:
`terminal_complete_verified_identity`, `mathematical_counterexample`
(reserved for a verifier receipt that says `DISPROVED`), `contract_rejection`
(every other typed exact rejection: completion refusal, `INPUT_INVALID`,
integrity failure; a nonresult); neither is displaced by a retry or by a
terminal identity for the same bytes,
`unsupported`, `unresolved`, `not_validated`. For a counterexample the worker
may re-run the qualified closed-object verifier once to report the first
failing pentagon or hexagon equation and its residue; that re-run is
labelled diagnostic only, retains no evidence and records its CPU
separately. Versions link to their predecessor, carry a rationale and the
experiment references they address, and are bounded by a per-method version
budget and a per-version experiment budget; exhaustion or abandonment is an
explicit `unresolved` or `withdrawn` conclusion. Every admitted experiment,
whatever its class, is one proposal slot of the run.

### D4 — The worker alone qualifies a version, for a declared experimental domain

A version is qualified when at least one of its candidates reached
`verifier_positive_identity_terminal` in the run, reopens as terminal
through the evidence owner and its retained parameter binds this exact
method version and input, and no in-domain experiment of that exact version
ended as a mathematical counterexample, contract rejection, invalid output,
unsupported output or implementation failure. Resource stops, unavailable
execution, ingestion failures, unresolved validations and unsupported inputs
are recorded as limitations. The qualification record names the declared
domain (the statement's input schema, prose and rank ceiling), the source,
program and statement digests, the qualified inputs with their retained
roots and identities, and what is not claimed. A proposer's assertion of
success has no effect. A qualified version may keep experimenting in the
run; a later in-domain experiment or validation that blocks the rule revokes
the qualification in the same request (the program's `validate` verb runs
the shared validation and then reconciles, and the shared verb refuses a
candidate written by another program, so no served validate verb bypasses
it; the record stays as history, the version cannot be re-qualified, and the
run manifest lists the revocation).

### D5 — Availability is scoped to an explicitly authorized method root

A qualified version becomes available automatically only in a later session
launched with `--method-roots` naming the run root that holds its records and
retained evidence; a run never reuses its own root. Before listing a version
as available the worker re-checks the qualification, version, source,
program and statement digests and the qualified domain against the frozen
statement, recomputes the rule from that root's worker ledger (so an
experiment or validation recorded after the qualification counts), and
reopens every qualified retained root through the evidence owner checking
that its retained parameter binds the version and input; a tampered,
revoked or unevidenced root is unavailable, never a verdict. `apply_method`
runs the frozen program bytes that passed that check on fresh inputs inside
the qualified domain (an input equal to a qualified input or to one already
applied in the session is refused before execution), records the reuse with
a portable root identifier, stops applying a version that produced a
blocking outcome under reuse in the session, and every output is validated
again; `feedback` addresses reused experiments through the method root.
Nothing is copied into trusted source. Reviewed installation as a repository
program, publication, database release and writer activation remain separate
human decisions, as in D9.

### D6 — Accounting and evaluation

Candidates written by a method carry the ruleset
`dsh-generated-method@v1:<name>@v<k>` or
`dsh-reused-generated-method@v1:<name>@v<k>` and the producer kind
`untrusted_worker`. `run_method` and `apply_method` declare `slots_charged`,
the number of admitted experiments, and the policy charges that count
against the proposal budget whether or not a candidate was written. The run
manifest gains an optional `method_development` summary for proposing runs
with one row per frozen version (ruleset label, experiments by class,
candidates, qualified, revoked) and the revocations; the yield report adds a
table per generated-method version label joined from the worker ledger
(experiments, failed executions, candidates, terminal positives,
counterexamples, contract rejections, distinct identities, verifier CPU and
diagnostic CPU separately, qualified and revoked), so complete verified
distinct identities, failures, duplicates and cost attribute to the exact
method version.
A neutral or unsuccessful outcome is reportable; a valid individual output
proves neither method completeness, novelty, general correctness nor an
efficiency improvement.

## Alternatives closed

- Loading a qualified method as a program or constructor at runtime
  (dynamic tool roster, plugin loading, `sys.path` mutation).
- A second verifier or a trust shortcut for generated output.
- Charging experiments to a new budget counter: every admitted experiment
  is a proposal slot; validations keep their budget.
- Automatic availability across all sessions or machines.

## Consequences

- ADR 0054 D9 remains the rule for `propose_program` and for adoption into
  trusted source; this record adds the experimental lane beside it.
- `method-development` is served in free exploration as a constructor-backed
  program; its verbs are the only path by which generated code runs.
- Focused G1 controls cover the family and the loop (on the real backend,
  or through an unconfined test double with the same driver contract where
  Seatbelt is unavailable; the confinement controls run only on the real
  backend); the interactive e2e adds a natural session, a labelled controlled
  failure injection whose rejection, diagnosis, revision and qualification
  must belong to one method lineage, and a reuse session on inputs the worker
  admitted as fresh.

## Nonclaims

This record certifies no category, qualifies or extends no verifier domain,
establishes no novelty, chooses no method share, activates no writer and
releases no product. A qualified method is an operational availability
record for an experimental scope, not a scientific result.
