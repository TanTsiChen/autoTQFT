# ADR 0039 D5 retention decision audit

Date: 2026-08-08

Status: independently audited and amended human decision accepted on
2026-08-08.  The decision changes the execution/retention proposition, not any
category-validity, equivalence, C8, release, writer, or product authority.

## Accepted amended decision

The accepted common production floor is
`normal_return_batch_archive_atomic@v1`.  Every complete presentation and
origin in one normally returned batch is published objects-first/root-last and
freshly replayed before any selection or verification.  A completed-empty
normal return has an exact zero-proposal root but no emptiness authority.  An
attempt that stops before its root is `NONTERMINAL`, contributes no scientific
or product state, and is never described as preserving an invisible failed
prefix.

`durable_acknowledged_prefix@v1` is conditionally mandatory rather than merely
available by cost preference.  A route must predeclare and implement it, or be
refactored into smaller archive-atomic normal-return batches, when complete
presentations can exist well before normal return and an exact rerun cannot
mechanically reproduce the same normalized presentation multiset and semantic
origins.  It remains an optional recovery enhancement for deterministic,
exactly replayable routes.  Sink failure stops the producer and remains an
operational nonverdict.

Finite-domain coverage, empty-locus, and global quotient claims separately use
`c8_subdomain_checkpoint@v1`; neither batch atomicity nor an acknowledged
prefix supplies C8.  Literal retention of every complete table that existed
only in volatile memory is not a common Stage-I requirement because the
current crash model can erase both the table and the only evidence it existed.
That stronger research objective remains open for a future persistent-
completion execution model.

The profile name `successful_batch_atomic@v1` is rejected as ambiguous:
“successful” could be misread as a mathematical verdict.  The selected name
says exactly that the boundary concerns operational normal return and archive
atomicity.

## Audited alternatives preceding the decision

The human decision must choose among three precisely different propositions:

1. **successful-transaction accounting:** quantify over every presentation in
   a normally returned batch that is atomically committed before selection;
   every no-root attempt is an incomplete nonverdict and a retry is a new exact
   attempt;
2. **durable-acknowledged prefix:** additionally retain each complete
   presentation after a route-specific synchronous finalization acknowledgement
   and expose an authenticated interrupted prefix; or
3. **literal volatile-completion retention:** quantify over every complete
   typed table that ever existed in process memory, even if the process died
   before invoking or completing durable finalization.

These are different propositions.  Root-last publication plus rerun cannot be
described as satisfying the second or third.  A synchronous finalization
journal can establish the second, not the third: a process can die after the
last coordinate makes a table complete but before durable acknowledgement.  A
route-scoped hybrid is possible, but the authority levels and names must remain
explicitly distinct.

## Current specification and implementation

Before the amendment,
[ADR 0039](../decisions/0039-solver-verifier-execution-contract-and-lossless-proposal-accounting.md)
required every complete presentation already materialized by one solver
invocation to receive exactly one disposition.  It also recorded the process-
death gap in the vector-return API and named a streaming/materialization
callback or an equivalent transactional boundary as the universal repair.
The accepted amendment replaces that unimplementable common interruption
claim with the normal-return floor and the route-conditioned prefix rule above.

The current root-last archive proves publication atomicity for an already
resolved exact closure.  A published root has a complete physically replayed
closure; a crash before the root exposes no published prefix; and retrying
storage of the same known closure is idempotent.  Existing archive crash tests
reuse that resolved closure.  They do not rerun a solver or establish which
presentations existed inside a failed solver invocation.

The current v2 proposal bundle and normal-return replay deliberately grant no
D5 or arbitrary-interruption authority.  A no-normal-return invocation cannot
carry observed presentations under that candidate schema.  The new v1-to-v2
bridge is process-local and authenticates only producer-shaped normal-return
bytes; it does not change this boundary.

The gap is concrete rather than hypothetical:

- `solve_pentagon` and `solve_hexagon` construct tables element by element and
  return only the completed vector;
- the full-ideal atlas can construct tables for earlier leaves before a later
  leaf or final replay becomes unresolved;
- refinement code pushes complete character solutions before returning its
  vector;
- the scalar Julia driver serializes the returned tables to complete specs as
  a second whole-batch operation; and
- the A1 child is complete inside the Julia process before its normal stdout
  return becomes visible to the Python adapter.

Thus a kill or later construction/serialization failure can leave an earlier
complete in-process presentation without any caller-visible disposition.

## Option A: transaction-committed successful-batch accounting

This option can prove:

- consumers never observe a published prefix;
- every published root closes and physically replays its exact artifacts;
- storage retry for the same known closure is idempotent; and
- a successful normal-return batch can be retained as a whole before category
  verification.

It cannot prove:

- which complete presentations existed inside a failed invocation;
- equality between an invisible failed prefix and a later rerun;
- a disposition or origin for that failed prefix;
- solver byte-determinism merely from deterministic intent; or
- C8, emptiness, equivalence, category validity, or search completeness.

Selecting this option therefore requires an explicit specification and name
change.  The later accepted name is
`normal_return_batch_archive_atomic@v1`.  It is not
per-invocation or arbitrary-interruption losslessness.  Every no-root attempt
is a nonverdict; the rerun is a separately identified exact attempt bound to
the request, random seed where applicable, runtime, component, environment,
and source closure.  Repeated exact runs compare the normalized presentation-
byte multiset, producer-return rows, and route-relative origin assignments;
their outer attempt envelopes are expected to differ.  Later validity or C8
gates remain unchanged.

This option keeps algebra-loop I/O absent and has a smaller interface, but an
interruption may require complete recomputation.  That is an engineering
tradeoff, not a mathematical justification for changing the claim.

## Option B: solver-side durable-acknowledged prefix

Under this option, a presentation enters the retained prefix only after a
synchronous durable finalization succeeds.  The boundary should have semantics
like

```text
commit_complete_presentation(exact_payload, exact_origin)
    -> durable_content_reference
```

The solver may not continue past that presentation until it receives the
commit acknowledgement.  Sink failure is an operational nonverdict and can
never be skipped or converted into a scientific disposition.

This option can retain every acknowledged complete-presentation prefix across
interruption, including duplicate exact artifacts with all distinct origins.
It still cannot prove unseen siblings, raw-CAS-candidate coverage, search
exhaustion, validity, equivalence, or C8.  A census campaign may still require
a complete rerun and exact deduplication.

It also cannot retain every table that was already complete in volatile
memory.  The exact counterexample is:

```text
t0  the last F/R coordinate is written and the table is schema-complete
t1  canonical serialization or the commit callback begins
t2  payload and origin reach durable storage
t3  the durable acknowledgement returns
```

A kill in `(t0,t3)` leaves no acknowledged entry.  Calling the table
“materialized” only at `t3` yields a mechanically checkable protocol, but would
be a semantic change from the former literal D5 wording.  The accepted profile
is therefore named `durable_acknowledged_prefix@v1` rather than claimed as
preservation of every volatile complete table.

An ordinary in-memory, asynchronous, or post-construction callback cannot
establish even the acknowledged-prefix proposition.  Strict implementation
requires an additive durable journal/event schema, an interrupted-invocation
prefix representation, and instrumentation at every selected scalar,
full-atlas, refinement, or symmetry route as well as its table-to-spec
finalization boundary.  Writes occur only at complete-presentation boundaries,
never per equation or inner loop.  Content-addressed payloads plus small origin
records can avoid redundant large writes, but batching without a durable
acknowledgement weakens the prefix proposition.

The compatibility vector return should remain temporarily as a differential
oracle: no-op and durable-commit modes must produce exactly the same complete
normal-return byte multiset and origin assignments.

## Boundary that must be fixed under the accepted profiles

Raw algebraic candidates and complete typed presentations are distinct.  D5
must not turn every Gröbner root or intermediate assignment into a complete
presentation obligation; raw-candidate disposition belongs to the separately
declared census/C8 claim.  Conversely, a fully constructed coordinate table
must not be relabelled “raw” merely because a later adapter has not serialized
it yet.  Under Option B such a table remains complete scientific data but is
outside the *acknowledged* retained prefix until finalization succeeds; a crash
therefore makes the attempt nonterminal rather than converting the table back
to a raw candidate.

The multiplicity-one/unit-open filter is a live boundary case: if it first
constructs a complete coordinate table and then rejects it, the final design
must either move the typed rejection into finalization before materialization
or retain an exact rejection disposition.

## Minimum implementation consequences of the decision

For the mandatory normal-return archive-atomic floor:

1. amend ADR 0039, contributor invariants, and route audits without retaining
   the old D5 name or authority bit;
2. bind the proposal closure to the root-last archive;
3. pre-bind exact attempt inputs and give every retry a separate auditable
   attempt identity;
4. fault-inject every archive and serialization crash point plus repeat-run
   byte/set comparison;
5. bind causal producer execution, implementation, runtime, environment,
   source closure, random seed where applicable, and the complete direct or
   nested child-invocation topology;
6. define the durability threat model and filesystem/storage assumptions;
7. archive completed-empty returns without inferring empty-locus authority and
   commit fixed fusion, braiding, A1, and empty-return controls; and
8. require CR-1 and every later eligibility consumer to use archive-aware
   validation rather than standalone content validation.

For every route on which durable-acknowledged-prefix semantics is required or
optionally selected:

1. freeze the complete-presentation finalization and durable-commit protocol;
2. extend proposal v2 with an authenticated interrupted committed-prefix form;
3. instrument every applicable producer route and fail closed on sink error;
4. test failure before and after every `k`th durable acknowledgement and after
   restart; and
5. prove exact equality between the new committed normal-return set and the
   compatibility vector-return oracle.

Neither profile grants category validity, equivalence, C8, census, release,
writer, product, novelty, external-union, or genesis authority.

Literal volatile-completion retention would require moving completion itself
into a durable transactional substrate so that no schema-complete table can
exist before a durable event.  In the current process model this approaches
coordinate-construction I/O and materially expands the trusted solver surface.
It is not recommended for Stage I merely to preserve the old wording.

## Accepted science-first rationale

The human decision accepted the independently audited recommendation with two
material refinements: the common profile has an unambiguous normal-return name,
and the acknowledged-prefix profile is mandatory for a mechanically
identified non-replayable route rather than merely available by cost
preference.  The resulting policy is:

- use renamed Option A as the common Stage-I production rule;
- require the separate archive-first successful-normal-return slice under all
  production routes;
- require a route manifest to select Option B's durable-acknowledged prefix or
  smaller archive-atomic batches when exact rerun cannot reproduce complete
  outputs; allow it as an optional recovery enhancement for expensive but
  deterministic and exactly replayable routes; and
- give finite-domain C8/census campaigns a third, separate durable
  subtree/frontier/cover checkpoint with its own mathematical domain semantics.

This is claim calibration, not efficiency overriding science.  Stage I must
strictly validate a positive, establish exact close-match dispositions against
its frozen reference universe, and later repeat source-blind product genesis.
It does not claim that volatile tables inside every failed invocation form a
census.  If a no-root attempt is always a nonverdict, no required campaign item
is marked complete, and the final successful batch is archived before
selection, Option A weakens none of those mathematical propositions.

Option B strengthens interruption recovery and provenance, not category
validity, equivalence, novelty, or completeness.  Even one hundred journalled
presentations do not prove a declared domain exhausted while an uncovered
branch remains.  Conversely, Stage I scope cannot justify discarding any
successful-batch sibling: all normally returned proposals and origins remain a
mandatory common requirement.

The accepted profiles are therefore distinct:

- `normal_return_batch_archive_atomic@v1` for every production route;
- `durable_acknowledged_prefix@v1` as a predeclared conditionally mandatory or
  optional route-specific profile; and
- `c8_subdomain_checkpoint@v1` for claim-bearing finite-domain coverage.

A route-specific journal cannot be enabled after seeing the result, cannot
carry validity/equivalence/novelty/C8 authority, must stop the route on sink
failure, must retain every duplicate origin, and must pass an unchanged-output
differential against the compatibility return path.  It should reference
content-addressed payloads plus origin events rather than repeatedly write
large data, and it must not introduce per-equation or algebra-inner-loop I/O.
