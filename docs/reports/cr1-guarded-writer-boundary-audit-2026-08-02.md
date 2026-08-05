# CR-1 guarded-writer boundary audit — 2026-08-02

## Scope

This audit asks one narrow question after the CR-1 root-last durable archive
passed: does a durable scalar-category or A1 receipt closure now qualify as an
input to the Atlas guarded writer, and what work may proceed without coupling
the closed-artifact component to product activation?

The answer is **no** to direct writer eligibility.  The archive closes exact
physical persistence; it does not establish scientific admission, a current
view, category identity, release scope, or product authority.  The accepted
single-writer architecture remains unchanged.

This report applies the already accepted rules in ADRs 0028, 0038, 0039, and
0040.  It authorizes no immutable rule, migration, database mutation, or
product activation.

## Mechanical findings

1. `prototype/closed_artifact_archive.py` freshly resolves a CR-1 closure,
   persists every object before its manifest root, replays physical bytes,
   and quarantines address collisions or corruption.  Its result explicitly
   grants physical archive authority while denying scientific, admission,
   product-writer, and product authority.
2. `prototype/solver_verifier_cr1_runtime_adapter.py` projects already issued
   receipts and typed dependencies into receipt state and receipt assembly.
   The assembly explicitly records that no guarded writer was invoked and
   grants no admission, current-view, writer, or product authority.
3. `prototype/atlas_successor_state_v1.py` is intentionally a baseline-only
   fold.  It assigns the candidate admission baseline `VALID/ACTIVE`, but has
   no approved validity or lifecycle events and sets
   `event_semantics_complete`, `released_state_established`, and
   `current_view_authority` to false.
4. `prototype/atlas_successor_assembly_v1.py` proves exact admitted-record,
   support, claim, dependency, conflict, and physical-manifest cover for that
   baseline.  It explicitly defers event semantics, current-view selection,
   the single guarded writer, release, and product authority.
5. `prototype/atlas_assembly.py` contains the existing common nonmutating
   writer proposal.  It requires an independently replayed exact spine scope,
   a closed assembled-revision history, and exactly one active revision for
   every expected spine.  It returns `NO_WRITE_PROPOSAL_ONLY`; it is not an
   escape hatch for unadmitted receipts or support records.
6. ADR 0039 separates presentations, verified receipts, exact equivalence and
   category-canon membership, and source-blind product rows.  Therefore byte
   identity, local validity, or durable persistence alone cannot determine
   the exactly-once product key.

The writer cannot repair a missing layer by recomputing it.  ADR 0039 D9
forbids category solving, verification, ideal computation, and equivalence
inside state, assembly, or writer code.

## Boundary decision

### 1. A durable CR-1 root is not a writer input

The durable archive is an inclusion-preserving proposal/receipt store.  Its
root may feed later released adapters, but it cannot itself establish:

- that a receipt is admitted under a released RuntimeContract;
- that all required validity, lifecycle, availability, and policy events have
  a unique current head;
- that conflicts are absent from the selected current view;
- that presentations have a proved category-canon identity under the exact
  applicable equivalence relation;
- that the selected release scope is complete; or
- that one product row exists exactly once per released category identity.

Any direct `archive -> product writer` path would collapse persistence into
scientific authority and is rejected.

### 2. There remains one common guarded writer

No CR-1-specific, symmetry-specific, canonicalization-specific, or support-
record-specific product writer may be added.  The eventual successor adapter
must reach the same common assembly and writer semantics used for every Atlas
record family.  Legacy records remain compatibility-only until an
item-accounted migration; they are not silently reinterpreted as successor
records.

### 3. Component release and product activation are separate gates

The scalar/A1 CR-1 component may finish its own exact-byte qualification
without waiting for a product writer.  Its contract must continue to deny
admission and writer authority.  Closing the component's guarded-writer
*review* means that its downstream boundary is now fixed; it does not mean
that guarded-writer integration or product activation is complete.

The first three items in the original component-local evidence list have since
completed at their declared candidate-evidence scopes under the final Runtime
binding: see the
[differential execution report](complete-envelope-a1-cr1-differential-execution-2026-08-03.md),
the
[independent old-A1 replay report](complete-envelope-a1-independent-replay-execution-2026-08-03.md),
and the successor
[fixed-profile and route report](cr1-independent-profile-union-replay-2026-08-03.md).
The last report closes built-in validation and independent execution coverage
for all 30 fixed registry profiles across the old-A1, current-A1, and
representative-scalar evidence set.

The remaining component-local release evidence is:

- released effective component contract;
- released runtime-environment attestation; and
- the separate human immutable-rule review.

### 4. Product eligibility requires a dependency-closed admitted current view

Before the common no-write writer proposal can consume successor records, the
following layers must be exact and released for the selected claim:

| Layer | Required proposition | Current status |
|---|---|---|
| CR-1 archive | Complete exact physical proposal/receipt closure | Candidate implemented and tested |
| Receipt adapter | Exact conversion from unchanged receipts to complete logical-coordinate presentation evidence, without subject or claim authority | Candidate implemented and tested; downstream consumption remains open |
| Support/claim join | Canonical based-ring support plus claim-selected C7 subject/equivalence evidence and receipt-backed successor claims | Open |
| Scientific admission | Fresh released assurance and dependency-closed admission | Candidate mechanisms exist; release open |
| Category identity | Exact equivalence membership and one category-canon identity for every selected product class | Claim-dependent; global product integration open |
| Current state | Closed validity/lifecycle event histories and dependency impact | Successor baseline only; events open |
| Post-admission gates | Complete expected-run, availability, and current-policy folds | Legacy proposal semantics exist; successor binding open |
| Common assembly | Conflict-free current records, complete support and item accounting, one active assembled head per spine | Successor current-view binding open |
| Release scope | Independently replayed exact selected spine set | Successor binding/release open |
| Guarded writer | Fresh no-category-algebra replay, exact scope bijection, intent/completion durability, one product mutation path | No-write legacy proposal exists; successor integration and actual writer open |

The applicable set/equivalence proposition is selected by the scientific
claim.  A one-object discovery-validity claim does not require a global census
proof, but a product uniqueness decision still requires exact exclusion or
merging against every close identity already in the selected product scope.
No cheap invariant may merge categories unless the released identity contract
proves it sufficient.

## Ordered implementation consequence

Two downstream work streams may proceed without changing this boundary:

1. Finish the remaining CR-1 component-local evidence above.  This keeps the
   solver/verifier interface and archive scientifically inert with respect to
   product admission.
2. Build the successor admission/current-view integration against the frozen
   receipt interface. The no-authority receipt-to-presentation-evidence
   adapter is now a tested candidate. Next consume it alongside canonical
   based-ring and claim-selected C7 support in the existing successor
   claim/assurance/admission stack; then close exact category-identity
   membership, events, post-admission folds, common assembly, and finally the
   existing no-write guarded-writer proposal.

The actual mutating writer comes only after both streams converge, the
external-source firewall and exactly-once migration/accounting gates pass,
and a separate human activation review accepts the frozen bytes.  External
database reproduction remains validation input and cannot enter source-blind
product causality.

## Required adversarial evidence for successor writer integration

The later integration must mechanically reject at least:

- a raw archive root, proposal bundle, or receipt presented as an admitted
  current view;
- missing, extra, duplicate, or multiply active expected spines;
- an unresolved exact-value conflict or a non-active/non-valid current record;
- a presentation merge supported only by bytes, fingerprints, numerical
  proximity, labels, or source position;
- an admitted node whose support/dependency closure is incomplete;
- a current event head whose impact proof belongs to an older admission
  universe;
- source-derived product origin or external-annex leakage;
- any state/assembly/writer category-algebra callback;
- equal-address unequal-byte input or corruption below a published root; and
- interruption between writer intent and completion, followed by a retry that
  would duplicate or partially publish a product row.

Positive evidence must include representative category-lane and symmetry-lane
verticals with unchanged mathematical receipts, exact category identity, one
active assembled head per expected spine, and byte-identical fresh replay.

## Science-first audit

- **Correctness:** persistence never becomes validity, admission, identity, or
  product authority; the writer consumes only already established exact
  propositions.
- **Accuracy:** proposal presentations, verification receipts, category-canon
  identities, admitted current records, and product rows remain distinct.
- **Completeness:** every selected proposal, origin, receipt, dependency,
  equivalence membership, event, conflict, scope item, and product row is
  accounted exactly once at the layer that owns it.
- **Rigor:** every transition is content-bound, independently replayable where
  required, typed on failure, collision-safe, and human-activated only at the
  immutable release boundary.

Efficiency follows only from consuming prior exact receipts and avoiding
scientifically redundant recomputation.  No time, memory, rank, level, or
other resource observation narrows the scientific universe or weakens a
required equivalence, completeness, or admission claim.
