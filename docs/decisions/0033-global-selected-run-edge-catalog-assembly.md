# 0033 — Global selected-run edge-catalog assembly

**Status:** accepted implementation decision, 2026-07-29; proposal scope,
assembly, conflict, history, and nonmutating writer controls implemented;
released content-bound validators, migration, and product authority deferred

**Builds on:**
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0024](0024-claim-calibrated-verification-lanes.md),
[ADR 0028](0028-normalized-immutable-claim-ledger-and-assembled-view.md), and
[ADR 0029](0029-stage-i-construction-and-relation-ontology-v1.md)

## Context

ADR 0029 makes one admitted typed edge an ordinary immutable MC-4 claim: its
subject is the exact edge key and its exact value is the positive role-typed
result. This correctly reuses admission, validity, availability, policy,
equal-proof retention, and unequal-value conflict semantics. It also exposes a
global assembly obligation that a per-category-spine view cannot discharge.

For example, one exact construction presentation may have two independently
admitted claims naming unequal category outputs. If each claim were assembled
only under its alleged output spine, the two values could enter different
local folds and never meet. Both local views could appear conflict-free even
though the logical edge key is globally inconsistent. Choosing an output spine
as the edge's anchor would presuppose the disputed result. Dropping one proof
by source priority, arrival order, or convenience would violate ADRs 0028 and
0029.

The repair must not turn Stage I into an unbounded requirement to enumerate
every mathematically possible relation. Relation capability, a selected finite
run's output completeness, and universal relation completeness are different
claims.

## Decision

### D1 — The CL identity is the edge-record identity

An admitted typed edge remains one MC-4 `CL` record. The exact claim key binds
the edge profile, key endpoints, equivalence scope, parameters, and
conventions; the exact claim value binds the positive result endpoints and
payload. An edge projection is a validated view of that complete CL and never
mints a second scientific identity.

Independent proofs of the same key and exact value remain independent CLs.
They are all retained. Claims with the same key and unequal exact values form
one typed conflict; no priority rule selects a winner.

### D2 — Every selected edge run has one global catalog scope

Before assembly, an independently replayed immutable scope partitions the
complete selected run into:

- required edge claim keys, for which a current positive claim is required;
- optional edge claim keys, for which absence of a positive claim is allowed
  only when the exact run still records a CL, AS, or AT disposition; and
- non-edge support claim keys required by the admitted edge proof closure.

The three partitions are exact, disjoint, and item-accounted. Every selected
edge key must occur in at least one produced CL, AS, or AT record. Every
logical record in the run must belong to the declared scope. A support key may
not be relabelled as an edge key, and an operational edge outcome may not be
used as a support-claim substitute.

This is a finite selected-run closure. It explicitly makes no universal claim
that all possible construction or relation edges have been enumerated.
Universal or theorem-domain relation completeness would require its own closed
domain and certificate.

### D3 — All selected edge values meet in one global conflict fold

The catalog reuses the exact MC-4 admission manifest, state fold,
availability fold, current-policy fold, and conflict report, but the policy
target is the global selected-run scope rather than any endpoint spine. The
policy key partition must equal the scope partition exactly. Expected-run
receipts must cover the complete physical roots and logical CL/AS/AT closure,
and the state fold's admitted claims must equal the receipt-derived claim set.

Consequently, every active effectively valid claim for one edge key enters the
same exact-value partition. An unequal value blocks the entire catalog
revision without changing the scientific validity of either proof. Equal
values retain every proof record.

### D4 — Product edges and external mappings are disjoint projections

After the global fold is conflict-free, each current edge CL is validated
against its registered edge profile and placed into exactly one projection:

- internal construction lineage and intrinsic categorical relations enter the
  proposal product-edge projection; or
- external exact mappings and invariant agreements enter only the validation
  annex.

The external projection cannot mint product origin, intrinsic lineage, or a
missing source field. Non-edge support claims remain a separate retained
support projection and do not become edges.

### D5 — Catalog revisions have one global active head

The catalog is an immutable supersession graph. A closed history must be
acyclic, include every predecessor, and have exactly one active global head.
Each historical revision is replayed with the exact validation context for the
run that created it; applying a newer run's callback environment to an older
revision is forbidden. The shared closed revision graph is the only state
inherited across those replay contexts.

A successor may expand or otherwise change the selected finite run only under
the same registered scope profile and an independently replayed new scope.
The old scope and revision remain addressable.

### D6 — The writer remains a nonmutating proposal guard

The writer proposal accepts only a closed history with one active head whose
scope is exactly the selected scope supplied to the writer. It binds the full
history, active revision, product-edge projection, validation-annex
projection, support projection, counts, and accounting digest. It records
`NO_WRITE_PROPOSAL_ONLY`, zero source-to-product leakage, no product mutation,
and no product authority.

Product activation still requires released content-bound edge, claim,
admission, gate, conflict, scope, assembly, and writer validators plus the
lossless historical migration required by ADR 0029.

## Rejected alternatives

- **Attach every edge only to an alleged output spine:** a disputed result
  would choose the conflict domain and could separate unequal values.
- **Choose one endpoint as a universal anchor:** construction, higher-arity,
  and external mapping profiles do not share a scientifically privileged
  endpoint, and an arbitrary anchor is not a conflict proof.
- **Run independent per-spine conflict folds and merge afterward:** a merge
  that does not refold exact logical keys has the original gap; a merge that
  does refold them is the global catalog defined here.
- **Require enumeration of every possible relation before retaining one
  edge:** this confuses local capability and selected-run accounting with an
  unbounded completeness claim.
- **Let external mappings share the product projection:** that would allow
  source records or invariant matches to acquire intrinsic product authority.
- **Replay old revisions with only the newest callbacks:** callback identity
  and run context are part of proposal validation; substitution can reject or
  reinterpret valid history.

## Consequences

- The proposal runtime now has a sound global conflict domain for typed edges,
  including construction claims whose alleged outputs differ.
- The same CL/AS/AT, assurance, admission, state, availability, policy, and
  conflict mechanisms serve object claims and edges; no parallel scientific
  truth system is introduced.
- Complete selected-run disposition is mandatory, but absence of an
  unselected relation remains unknown and no universal relation census is
  implied.
- Product and validation-annex edge projections are mechanically disjoint,
  and multiple equal proofs remain visible.
- The A1 construction binding and structural reverse/Deligne/external controls
  are implementation evidence for MC-5, not released validators or product
  records.
- MC-6 migration must remint each qualifying historical edge occurrence into
  this scoped global path or give it an explicit lossless non-product
  disposition.
