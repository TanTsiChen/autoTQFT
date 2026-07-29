# 0028 — Normalized immutable claim ledger and assembled object view

**Status:** accepted scientific-design decision, 2026-07-28; proposal-only
CK/CL/AS/AT/ER/AB schemas, physical DAG codec, and proposal-only admission,
validity, dependency, lifecycle, expected-run, availability, and policy-coverage
mechanisms implemented, together with proposal-only typed conflicts, complete
assembled revisions, independently replayed spine scope, and a nonmutating
writer guard; released validators, guarded admission/product writer,
migration, and product activation remain deferred

**Builds on:**
[ADR 0014](0014-kb-storage-canonical-text-ledger-plus-derived-query-index.md),
[ADR 0015](0015-kb-federation-theory-realization-canons-spine-identity-schema-evolution.md),
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0025](0025-open-world-faceted-modular-category-atlas.md),
[ADR 0026](0026-same-child-umtc-profile-join.md), and
[ADR 0027](0027-stage-i-core-characterization-vocabulary.md)

**Evidence review:**
[Modular-category classification semantics and authority audit](../reports/modular-category-classification-semantics-authority-audit-2026-07-28.md)

## Context

The historical KB stores evolving classification, grades, derived values, and
characterization inline with category presentations. That form is convenient
for a small debug snapshot but conflicts with the accepted product semantics:
claims may concern different parents or refinement children, acquire new
evidence independently, be superseded without changing the mathematical
object, or conflict under one proposition key. Rewriting one large object row
for every evidence change also obscures the distinction between object
identity and record history.

The opposite extreme is also insufficient. A directory of detached claim or
evidence hashes with no object-record closure would allow orphaned assertions,
unresolved endpoints, and query-dependent views of what the product contains.
ADR 0014 already fixes committed canonical text plus an untrusted derived
query index, while ADR 0023 fixes immutable normalized edges and assembled
record revisions. Claim storage must extend those decisions rather than
create a third storage architecture.

## Decision

### D1 — Use a normalized canonical claim ledger with assembled object revisions

The canonical theory product separates six roles:

1. a stable mathematical spine identity;
2. immutable primary coordinate artifacts containing complete exact `N/F/R`
   and applicable refinement data;
3. immutable typed scientific claim records;
4. immutable assessment, attempt, and evidence-validity records;
5. immutable assembled spine-record revisions containing exact references to
   the admitted records above; and
6. deterministic object-centric exports and query indexes with zero
   independent scientific authority.

The spine identity does not absorb an evolving claim. The assembled revision
does not copy mutable claim bodies. It closes a portable canonical snapshot by
referencing exact immutable records and naming the exact revisions it
supersedes.

### D2 — Primary category coordinates are artifacts, not characterization claims

Complete exact `N/F/R` and refinement-child coordinates remain the primary
category objects required by ADR 0027. Large presentations may live in
content-addressed canonical artifacts referenced by the spine record. Every
reference retains or resolves the complete canonical identity envelope and
loads the exact bytes through a release-manifest-bound validator.

A digest alone is not an object, equality decision, or proof. The release
bundle must contain the referenced bytes, canonical envelope, parser profile,
and replay path. Claim storage cannot replace `F/R` with `S/T`, a fingerprint,
an external record, or a detached hash.

### D3 — One logical claim expresses one versioned proposition on one exact subject

Every scientific claim record contains at least:

- an exact subject reference, including its parent/refinement-child level;
- a versioned proposition or profile identifier;
- its exact value or logical polarity;
- every premise, quantifier, convention, and invariance/equivalence scope;
- the checker, ruleset, and proposition schema;
- a canonical set of exact evidence references and required replay results;
- its content-derived claim-record identity; and
- any exact prior claim-record revisions that it supersedes or augments.

A separately canonicalized `claim_key` contains the subject, proposition id,
semantic context, and quantifier but not ingestion order or evidence. It is the
key under which released proposition rules detect exclusivity, compatible
duplicate evidence, and contradiction. The claim-record identity still binds
the complete evidence-bearing body, so adding evidence creates a new immutable
record rather than mutating an old one.

### D4 — Proved values and nonterminal assessments use different records

An admitted scientific claim contains a proved exact value. For a Boolean
predicate, both `true` and `false` require affirmative exact evidence for that
value; a proved negative is not inferred from absence or failed search.
Multi-valued and exact-quantity claims carry their exact value language rather
than being forced into a Boolean field.

`UNRESOLVED`, `NOT_EVALUATED`, `NOT_APPLICABLE`, timeout, unsupported input,
incomplete input, rejected candidate witness, and implementation failure are
assessment or attempt outcomes. They remain queryable and may block a required
product gate, but they are not admitted false scientific claims. The storage
contract therefore does not reuse the top-level classifier's
`DISPROVED`-means-inconsistent token as an ambiguous predicate value.

### D5 — Evidence references are replay obligations

Every evidence reference binds a canonical repository- or
release-bundle-relative path, exact bytes, artifact profile, asserted outcome,
and registered replay validator. Admission reloads the bytes, checks their
content identity, parses them under the released contract, and verifies that
the replay establishes the exact claim body.

Independent evidence may produce multiple compatible claim records under one
claim key. A deterministic assembler retains all admitted evidence or an exact
superseding revision; it never selects a preferred source by arrival order.
Self-asserted producer fields, external labels, and hashes without replay grant
no authority.

### D6 — Conflicts block release rather than invoking last-writer-wins

Released proposition profiles declare which values under one `claim_key` are
exclusive, compatible, implied, or incomparable. Two independently valid
exclusive values create a typed scientific-record conflict and block every
snapshot that would contain both. The conflict is not a digest collision and
is not resolved by file order, source priority, timestamp, majority vote, or
arbitrary primary provenance.

A correction is represented by new evidence plus an explicit supersession or
validity event. Historical records remain addressable. An invalidated record
cannot appear in the effective assembled view, but its bytes and disposition
remain in the canonical history.

### D7 — Logical claim identity is independent of physical file granularity

The semantic unit is one independently addressable logical claim. Physical
storage need not create one filesystem file per scalar claim. A verifier run
may emit a canonical claim-set bundle when:

- every contained claim has its own canonical logical identity;
- the bundle has an exact item index and complete item-accounting digest;
- each claim can be independently resolved, replayed, compared, conflicted,
  superseded, and referenced; and
- changing one item creates a new bundle without changing any unaffected
  logical claim identity.

This permits sharding and batching without turning file layout into scientific
semantics or weakening item-level completeness.

### D8 — Assembled spine revisions close the canonical object view

An assembled spine-record revision references the exact current set of:

- primary coordinate artifacts;
- categorical-profile and core-characterization claims;
- admitted optional claims;
- origin, provenance, membership, construction, and relation edges;
- assessment and evidence-validity records required to explain open gates; and
- exact prior assembled revisions in its `supersedes` set.

The released assembler validates all endpoint envelopes, artifact bytes,
profiles, claims, conflicts, and supersession closure before minting the record
revision. A release snapshot binds exactly one effective assembled revision per
object while retaining the complete append-only history.

### D9 — Object-centric inline views are derived and portable

The project may generate object-centric text exports in which
resolved primary data, claims, blockers, construction lineage, and relations
are displayed inline for scientists and agents. It may also rebuild SQLite or
a later relational query service from the same canon.

These views are deterministic projections. They cannot mint, suppress,
supersede, or adjudicate a claim. Every displayed value links back to the exact
canonical record and evidence closure. The released text bundle remains fully
resolvable without the derived SQL index.

### D10 — External validation remains outside product claims

External source assertions, bytes, field absences, fingerprint matches, and
mapping assessments remain in the validation annex. An authenticated external
record may acquire a typed exact mapping edge to a product category after the
required comparison, but it cannot become product origin, primary `N/F/R`
data, construction lineage, or intrinsic claim merely by being copied into a
claim bundle.

### D11 — One guarded writer and a closed release manifest own admission

Solvers, constructors, external adapters, and AI agents emit untrusted proposal
or evidence artifacts. Only the released guarded writer may validate and mint
claim records, assessment records, assembled revisions, and admission events.
Intent/completion events preserve interruption safety and idempotence.

The release manifest enumerates every canonical root, bundle, validator,
registry, assembled revision, and reference closure. Missing artifacts,
unknown profiles, unresolved references, duplicated logical items, changed
bytes, record conflicts, and incomplete item accounting fail closed.

## Rejected alternatives

- **Mutable inline claims in the object JSON:** evidence evolution rewrites an
  unchanged object and invites parent/child and provenance conflation.
- **Detached claim hashes without exact envelopes and replay:** integrity
  addresses do not establish identity or scientific truth.
- **A claim directory with no assembled object revision:** the product has no
  canonical closed answer to which claims belong to the released object.
- **SQL as the scientific canon:** it conflicts with ADR 0014 and loses the
  committed exact-text audit boundary.
- **Last-writer-wins or source-priority conflict resolution:** storage order is
  not scientific evidence.
- **One mandatory file per claim:** logical granularity is required; a physical
  small-file explosion is not.

## Consequences

- The proposal mechanism implements CK v1; CL/AS/AT v2; ER v1; and AB v1.
  Every v2 record binds one AB whose one evidence reference denotes a
  self-contained complete proof-artifact package. The AB binds the exact
  assertion and outcome, freshly replays the package, and accounts for the
  evidence/replay support pair. This is not expected-run completeness,
  released validation, admission, current validity, or product authority.
- A canonical tagged DAG codec physically interns repeated complete identity
  envelopes while preserving logical identities. It accounts all reachable
  CL/AS/AT records but cannot show that an omitted expected record ever
  existed; an independently replayed expected-item manifest/receipt remains
  mandatory.
- Proposal validation-suite manifests, admission receipts, monotone
  dependency-closed admission manifests, dependency-impact proofs, explicit
  validity/lifecycle event chains, and deterministic state folds are now
  executable. An exact receipt supplies the baseline; no event does not.
  Manifest descendants cannot remove inherited receipts; current folds require
  impact recomputation when new dependents enter; no-op and sibling transitions
  reject; and lifecycle retraction, operational outcomes, and nominal
  supersession have no implicit scientific-invalidity authority. These outputs
  explicitly deny released admission, current product validity, and product
  authority.
- Proposal expected-run manifests require an independently replayed exact root
  set and complete logical CL/AS/AT closure; a completion receipt freshly
  unpacks and compares both. Scope-specific availability and current-policy
  events are independent predecessor chains: no event means
  `NOT_ESTABLISHED`, no-op and sibling heads reject, and neither axis changes
  scientific validity. Availability covers the complete admitted history and
  full resource closure, not only currently displayed records. A current-policy
  manifest partitions the complete object-scoped claim-key universe into
  required and optional keys; every active effectively valid record is
  retained and must be covered, including records with unequal values. Policy
  coverage does not resolve those values. These outputs also explicitly deny
  product authority.
- A separate proposal conflict fold partitions every policy-current record by
  exact key and exact value. Equal-value records all remain visible; unequal
  exclusive values form typed conflict groups and block assembly without
  changing scientific validity. The proposal assembled revision cross-checks
  all admitted CL and in-scope AS/AT keys against the complete policy scope,
  requires the policy-current set to equal the complete ACTIVE/effectively-
  VALID state set, binds the full normalized-edge history, all gate folds,
  expected receipts, artifacts, and revision lineage, and fails closed on any
  mismatch. An independently replayed release-scope manifest fixes the exact
  expected spine set. The guarded-writer proposal validates one active
  assembled head per expected spine and records `NO_WRITE_PROPOSAL_ONLY`; it
  performs no product mutation and has no product authority.

- MC-4 extends the already accepted ADR-0023 normalized-edge model to profile,
  invariant, and predicate claims; it does not introduce a parallel database.
- Existing `classification`, `derived`, and `characterization` fields remain
  migration inputs. They do not become mutable successor fields.
- MC-5 may now define construction and relation edge profiles against the same
  exact endpoint, evidence, conflict, and assembled-record machinery.
- MC-6 must define lossless legacy dispositions and the public distinction
  among historical assertions, admitted current claims, and nonterminal
  assessments.
- No current KB row, ruleset, registry, or product authority changes through
  acceptance of this storage design alone.
