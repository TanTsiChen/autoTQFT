# Successful normal-return batch preselection retention audit

Date: 2026-08-08

Status: read-only chain audit complete; the narrow proposal-only archive and
selection-qualification candidate is implemented and independently accepted
at explicit no-authority scope.  It is not integrated into the CR-1 successor
or production transaction.  The later amended ADR-0039 D5 decision selects
normal-return archive atomicity but does not promote this candidate.  A
2026-08-13 additive checkpoint now composes the archive with a local causal
scalar F/R attempt and separate C8/quotient/accounting endpoints, as recorded
below.  This report grants no trusted producer-causality, identity, admission,
release, current-view, writer, product, external-union, or genesis authority;
validity, coverage, and equivalence receipts remain limited to their exact
tested candidate propositions.

## 2026-08-13 successor checkpoint

The original audit correctly found that the then-current CR-1 path did not
mechanically require a durable full-batch root before selection.  The additive
candidate path now closes that local ordering without rewriting the historical
CR-1 release candidate:

```text
durable prelaunch intent -> one producer normal return
    -> complete objects-first/root-last batch -> fresh reload
    -> selected closed-object verification
    -> separately requested C8 and exact quotient replay
    -> terminal per-parent family accounting
```

The full-ideal F producer retains every atlas leaf witness and every complete F
presentation before verification.  Every proved F parent then receives exactly
one separately predeclared R-family attempt.  A completed-empty R batch is
retained as execution history but becomes an empty-locus result only after a
separately archived candidate is independently replayed by the C8 checker.
Positive families analogously require exact count replay.  F and joint F/R
partition proposals are archived without authority and accepted only after the
quotient executor recomputes the complete Gauge and `Aut(N)` action.

The source-blind `Vec(Z_2)` control closes two F presentations, four total F/R
presentations, both quotients, and exact positive/empty parent accounting.  It
then reads the hash-pinned frozen `R2_001` release and obtains the same complete
coordinate sets.  The source-blind noncommutative `Vec(S_3)` control closes a
real zero-member R family.  Corruption, missing or duplicated members, changed
origins, early verification, invalid family projection, and malformed terminal
accounting fail closed.

This is candidate data-plane evidence, not an authority upgrade.  The intent
binds selected component bytes but does not close their transitive source,
native runtime, environment, or host/storage trust assumptions.  It neither
integrates the released scalar/A1 CR-1 successor nor supplies current-view,
writer, product, external-union, or genesis authority.  Exact transport of an
already frozen campaign presentation is a separate lineage and cannot claim
that a solver ran.

## Exact question

After one solver or constructor returns normally, does the current chain retain
every complete returned presentation and every distinct origin before an agent
or verifier selects one proposal?  If the logical answer is yes, is that full
batch already durably published and mechanically required to precede
selection?

At the date of the original read-only audit, the two answers were different:

- the current proposal and CR-1 logic retains the complete normal-return batch;
  no selection-first logical data loss was found; but
- the current execution order does not yet require a durable full-batch root to
  exist and fresh-reload before selection or verification.

Consequently the release path cannot yet claim successful-normal-return
archive-first retention, even though its local proposal and owner projections
are lossless.

## What is already mechanically established

The scalar F/R adapters traverse every normal-return row.  Equal typed exact
presentation bytes coalesce to one proposal reference while every distinct
materialization retains its own origin.  Distinct proposal bytes remain
distinct.  The v2 normal-return replayer reconstructs every producer row,
proposal, and origin from the producer-return bytes and requires exact equality
with the complete declared bundle.

The additive real-batch v1-to-v2 bridge retains the exact request, immutable v1
bundle, producer return, all proposals, and all origins for one direct
invocation.  It rejects missing, extra, exchanged, or mutated members.  Its
focused control includes two byte-identical materializations and confirms one
proposal with two origins.  The bridge is intentionally process-local and does
not authenticate that the producer actually ran.

CR-1 collection includes the complete v1 bundle, every proposal artifact, and
every origin artifact.  Before selected-owner projection, the CR-1 replay
requires the supplied origins to equal the complete bundle owner union and
reconstructs all materialized producer rows.  The later origin-support
projector derives one selected proposal's exact owners only after rebuilding
that full owner map; callers cannot supply an owner subset or superset.

The route manifest binds the complete source-artifact index.  State and
assembly correctly retain selected verification receipts rather than copying
every proposal into state, while their current CR-1 dependency chain still
reaches the complete v1 bundle and origins.  The physical artifact archive
already implements objects-first, root-last publication, directory and object
durability, collision quarantine, fresh reload, and crash-recovery controls.

These facts are exercised separately by:

- `prototype/solver_verifier_proposal_adapters_test.py`;
- `prototype/solver_verifier_normal_return_replay_candidate_test.py`;
- `prototype/solver_verifier_real_batch_v2_bridge_candidate_test.py`;
- `prototype/solver_verifier_cr1_adapter_test.py`; and
- `prototype/closed_artifact_archive_test.py`.

Separate passing tests do not prove the missing cross-layer ordering.

## Missing preactivation proposition

The current common order is logically

```text
proposal batch -> select/verify -> construct CR-1 closure -> durable archive
```

rather than a mechanically required

```text
complete batch -> durable root -> fresh reload -> selection qualification
               -> verification/CR-1 successor
```

The v2 bundle, normal-return replay receipt, and bridge envelope are not yet a
durable parent of the CR-1 state/assembly path.  A normal return followed by a
verifier or composition crash before root publication can therefore leave the
complete batch only in process memory.  Existing physical archive tests prove
the archive primitive, not that the solver/verifier path invokes it before
selection.

There is also no one end-to-end control that combines all of the following:

- one exact payload materialized under two distinct origins;
- a distinct unselected sibling and its origin;
- durable publication and fresh reload before selection;
- exact selection of either proposal from the same archive without producer
  rerun; and
- downstream membership, assurance, origin-support, and state dependencies
  that retain the full archive root while keeping pure membership independent
  of occurrence evidence.

Multi-invocation and nested first-positive topology remains explicitly outside
the current direct-invocation bridge.  No evidence in this audit may be
extrapolated to it.

## Selected narrow candidate design

This design was common to both audited ADR-0039 alternatives and remains the
data-plane candidate for the accepted normal-return archive-atomic floor.  The
accepted decision separately treats an invocation with no root as
`NONTERMINAL` and assigns no invisible interrupted prefix.

1. Construct a no-authority normal-return-batch root from the exact
   `ResolvedProposalBatchV2Bridge`.  Bind the request, v1 and v2 bundles,
   producer return, normal-return replay receipt, bridge envelope, every
   proposal and origin reference, complete artifact index, cardinalities, and
   one exact accounting digest.
2. Publish those bytes through the existing objects-first/root-last archive and
   fresh-reload the root.  Only a successful reload may create a process-local
   loaded-batch capability.
3. Derive a selected-proposal qualification from that loaded full batch.  The
   caller supplies only the selected proposal reference; the implementation
   reconstructs its exact owners from the complete v2 bundle.
4. In the later integration, a CR-1 successor consumes the durable batch root,
   selection qualification, and selected verification receipt.  State and
   assembly continue to fold receipts and retain the full proposal archive by
   dependency rather than duplicating it into state.
5. The origin-support layer replays its selected owner set from the same full
   durable archive.  Selection never becomes an archive filter.

The initial candidate must keep
`producer_normal_return_causally_established`, arbitrary-interruption
losslessness, and every scientific or product authority false.  A
producer-shaped exact return is not proof that the source-bound producer
executed.

## Implemented candidate and independent audit

The candidate is implemented in
`prototype/solver_verifier_normal_return_batch_archive_candidate.py` with two
candidate schemas and one adversarial control.  Its archive root binds the
exact request, v1/v2 bundles, single producer return, producer-specific replay
receipt, bridge envelope, every request input, every proposal and origin, the
exact resolver set, counts, and accounting digests.  After publication, each
selection call physically reloads the entire closure and reconstructs the v2
owner map.  The caller supplies only a proposal identity.

The first implementation incorrectly allowed an importable private Python
token plus an entirely in-memory closure to mint archive-persistence facts.
That was a blocking scientific-boundary defect even though the bytes were
internally consistent.  The corrected implementation treats both token and
handle as non-evidence: every `*_authority` field is fixed false, a selection
qualification records only a non-authoritative physical-load observation, and
archive-aware revalidation is mandatory.  The old exploit now produces only a
zero-authority handle and cannot qualify a proposal without a real archive
path and manifest.  A stale handle also fails after any archived object is
corrupted.

The final independent review found no blocking defect and accepted this only
as a no-authority candidate.  The focused candidate, upstream normal-return
replay and bridge, and generic physical-archive controls pass.  Additional
manual checks reopened completed-empty fusion, nonempty braiding, and A1
normal returns with all authorities false.  The committed positive vertical is
still fusion-shaped; fixed braiding, A1, and empty-return controls remain
required before claiming all-three-route regression closure.

Standalone qualification validation checks only canonical structure and
content addressing and is deliberately powerless.  Any later eligibility
consumer must call the archive-aware validator.  Coherently reminted bridge
bytes may be archived as untrusted proposal data, but cannot thereby establish
causal producer execution or any mathematical verdict.

The current selection API reloads and replays the full batch for every
proposal and repeats that work during archive-aware document validation.  This
is scientifically safe but has approximately proposal-count times batch-size
work.  Before high-throughput activation, profile a transaction-scoped fresh
load that can qualify several proposals while retaining the same full-batch
and no-authority boundary.  This is an optimization opportunity, not grounds
to weaken retention or skip archive-aware validation.

## Focused controls and remaining route coverage

The principal batch contains payload `A` under origins `o1` and `o2`, plus a
different payload `B` under origin `o3`.  It must reopen as three
materializations, two proposals, one byte duplicate, and three origins.

Archive construction runs with solver, verifier, selection, equivalence, C6,
C7, and writer entrypoints fatal.  After restart, selecting `A` must derive
exactly `{o1,o2}` while leaving `B/o3` reopenable; selecting `B` from the same
archive must then succeed without producer rerun.  The test rejects:

- missing `B` or `o3`;
- selected-owner subsets, supersets, duplicates, or cross-proposal exchange;
- producer-row, order, solver-index, request, v1/v2, receipt, or proposal-byte
  mutation, including reminted outer envelopes;
- a stale replay receipt;
- an absent, partial, corrupt, or colliding archive object;
- selection before a durable root and fresh reload; and
- a downstream successor that omits the full batch parent.

The implemented fusion-shaped control covers the full principal `A/o1,o2` plus
`B/o3` proposition, owner and byte mutations, pre-root selection, pure-memory
token forgery, post-publication corruption, and the no-solver/no-verifier/no-C7
boundary.  The generic archive control separately covers mid-object failure,
all-objects-before-root failure, root-link-before-directory-durability failure,
retry, and restart.  Together these prove only successful-transaction atomic
retention for the tested bridge.  They do not prove a committed prefix from a
solver invocation that did not return, nor all-route regression closure until
the fixed braiding, A1, and empty-return controls are committed.

## ADR-0039 D5 boundary

The accepted common D5 profile is
`normal_return_batch_archive_atomic@v1`.  A failed no-root invocation remains
`NONTERMINAL`, and a separately identified exact rerun must pass archive and
serialization crash injection plus successful-run byte/set comparison.  No
invisible interrupted prefix is claimed or reconstructed.

Where the accepted route rule requires or optionally selects
`durable_acknowledged_prefix@v1`, the solver additionally blocks
after each complete presentation until a durable acknowledgement and the
release gate must authenticate the committed prefix across every
acknowledgement/restart fault point.  The successful-normal-return archive is
still required; it does not supply that stronger prefix evidence.

Thus this narrow archive-first normal-return object implements part of the
selected common data plane.  The additive successor now supplies a locally
observed attempt/topology binding, fixed all-route controls, and separately
composed C8 checkpoints.  Production activation still requires trusted
source-bound causal execution, complete implementation/runtime/environment and
failure-model closure, CR-1 consumer integration, and an authority-bearing
immutable successor.  The narrow archive object itself does not implement a
route-specific acknowledged prefix and never turns a normal-return root into a
C8 result.
