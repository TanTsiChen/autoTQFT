# 0038 — Versioned successor claim runtime and admitted support records

**Status:** accepted human runtime-architecture decision, 2026-07-31;
release-candidate implementation authorized, immutable rule release, migration,
writer activation, product activation, and genesis use deferred

**Decision handle:** `SYM-CLAIM-A1`

**Builds on:**
[ADR 0028](0028-normalized-immutable-claim-ledger-and-assembled-view.md),
[ADR 0034](0034-exact-primary-artifact-envelopes-and-validator-boundaries.md),
[ADR 0037](0037-certificate-backed-based-ring-canonicalization-release-architecture.md)

**Pre-decision audits:**
[guarded-admission gap audit](../reports/based-ring-canonicalization-guarded-admission-gap-audit-2026-07-31.md)
and
[successor claim-runtime architecture audit](../reports/successor-claim-runtime-architecture-pre-audit-2026-07-31.md)

## Context

The ADR 0037 release candidate separates logical N, N-validity-v2,
canonicalization, the unchanged based-ring subject, and the stronger pullback
plus complete `Aut(N)` context. The exact registry audit found that the legacy
claim runtime binds the root identity and subject/artifact registries at module
import, so callbacks cannot replace that vocabulary.

The schema audit found a second gap. Assurance-v1 stores a fixed replay verdict
but not the complete E3 component result or the separate support propositions.
A claim key also validates its subject before its assertion, assurance bundle,
or admission receipt exists. Keeping subject resolution only in an ambient
callback would therefore leave the admitted record without a closed derivation
of its subject. Anchoring the support to an arbitrary predicate claim or
collapsing it into the logical N artifact would change the accepted scientific
semantics.

## Decision

### D1 — One engine is bound by one explicit immutable runtime contract

Record, dependency, assurance, admission, state, conflict, assembly, and writer
operations must consume one explicit content-bound `RuntimeContract`. Ambient
registry mutation, import-order semantics, automatic successor fallback, and
implicit registry upgrade are forbidden.

Static registry and schema semantics may be compiled once per process after a
complete validation. Every later use must still verify the identical source
bytes and every scientific instance must be freshly validated. This is exact
reuse of static proof work, not weakened validation.

### D2 — Legacy and successor adapters remain semantically disjoint

The current public runtime remains a thin legacy adapter over the common
engine. It must reproduce every existing canonical identity, document,
conflict, fold, assembly, and writer proposal byte-for-byte.

The successor adapter binds new versioned claim and support schemas plus the
successor identity, effective subject/artifact, and component registries. It
must not reinterpret or silently upgrade a legacy record. Every historical
occurrence remains compatibility-only until an item-accounted migration
disposition.

### D3 — Subject resolution is a typed reusable support record

A `scientific_subject_resolution_record` binds exactly one subject to:

- its complete primary artifact identity;
- every required local-validity and canonicalization proposition identity;
- the closed evidence package and complete replay-result identities;
- the exact component bindings and runtime contract;
- its typed positive outcome; and
- every support dependency.

It is not an Atlas proposition claim, a category identity, or a product row.
For a based ring, positive matching N-validity-v2 and canonicalization resolve
the unchanged `based-ring-canonical-key@v1` subject. The stronger equivalence
context is not a premise.

### D4 — Additional artifact relations are separate typed support records

A `scientific_artifact_relation_record` binds an additional artifact to its
exact subject, support propositions, component result, endpoints, and allowed
consumer scopes. The complete based-ring pullback plus `Aut(N)` context uses
this record and is required only by the selected complete scalar F or joint
F/R equivalence consumers. It is neither required by N-only subject resolution
nor part of category identity.

### D5 — Support and claims use one normalized admission graph

Subject-resolution records, artifact-relation records, and scientific claim
records are distinct typed nodes admitted through the same dependency,
assurance, admission, state, collision, release-scope, and assembly
architecture. A successor claim references every admitted subject and artifact
support node required by its exact contract.

No arbitrary predicate such as rank or commutativity serves as an anchor for
subject existence. Missing support cannot be supplied only through runtime
state or an unrecorded callback.

### D6 — Assurance retains complete component-bound E3 evidence

The successor assurance profile retains the closed logical package, each
individual independent checker result, the composite E3 result, exact
proposition and support-record targets, component bindings, runtime contract,
and complete support-item accounting. One immutable replay result may be
reused only under identical input, package, proposition, component, runtime,
route, and assurance bindings.

The multi-blob package remains one logical evidence object with a closed member
manifest. Its physical members are not inflated into unrelated top-level
claims.

### D7 — Typed failure boundaries remain non-negotiable

Only a completed validator rejection may reject evidence. Scientific
disagreement, unsupported scope, capability failure, resource failure,
interruption, and implementation failure remain distinct typed non-verdicts.
No operational result refutes a category or removes a candidate.

### D8 — There is still one state, assembly, and guarded-writer path

The assembled view accounts for the complete admitted claim and support
dependency closure. Only that common assembly may reach the existing single
guarded writer. No support-specific ledger, writer, mutable result table, or
parallel product authority is permitted.

A support admission alone grants no product authority and no transitive F, R,
refinement, categorifiability, novelty, realization, or census conclusion.

### D9 — Scientific scope is not selected by resources

Rank, level, coefficient size, proof size, time, memory, machine capacity, and
observed performance never narrow a proposition, support requirement, replay,
or admission universe. Static-contract reuse and single E3 replay remove only
scientifically redundant work; they introduce no scientific cutoff and no
time-for-space substitution.

### D10 — Acceptance authorizes implementation, not release

This decision authorizes only a release-candidate runtime and its
qualification. It changes no released identity, current product entrypoint,
historical record, database row, writer authority, or genesis rule.

## Rejected alternatives

- Copying the claim/state/assembly stack for v2 is rejected because duplicated
  scientific logic can diverge.
- Keeping subject support outside the normalized ledger is rejected because
  admitted records would not close their own provenance.
- Reinterpreting legacy artifacts or mutating module globals is rejected
  because validity would depend on process state rather than content.
- Repeating complete E3 support inside every predicate claim is rejected
  because it destroys exact reusable admission and creates multiple provenance
  histories for one subject.
- A canonicalization-specific ledger or writer is rejected because it creates
  competing authority.

## Release-candidate implementation checkpoints

The first authorized support slice is implemented and adversarially replayed:

- identity overlay v9 adds only RuntimeContract, subject-resolution-record,
  and artifact-relation-record profiles; its semantic SHA-256 is
  `7ee0173599c2eb18c3ffb7a1e19118b1c513e6582fa1044f1fe880466dbd8c1a`;
- the explicit support-validation RuntimeContract binds the exact Atlas,
  identity, effective subject/artifact, component, schema, and validator
  closure; its now-superseded candidate-1 semantic SHA-256 was
  `6301814fda5356cb2e4b4085c2985db3ab1e63094c20aa302913a20530bdf602`;
- one complete Fibonacci E3 vertical mints and replays the separate based-ring
  subject-resolution and F/F-R-scoped context-relation records; targeted
  E3, component, dependency, scope, context-leakage, path, and authority
  mutations fail closed; and
- the support candidate reported that shared-engine extraction, successor
  assurance/admission/state/assembly, legacy byte-exact differential, and
  guarded-writer integration were not implemented or authorized.

The second authorized candidate milestone now adds:

- identity overlay v10, extending immutable v9 with exactly assurance-bundle,
  generic record-admission receipt, and dependency-closed admission-manifest
  profiles; its semantic SHA-256 is
  `bfb2628a42b3d2fa8cf8453e79fa6a5a9bbb6c47006ea322a97366f342c026af`;
- RuntimeContract candidate 2, which supersedes candidate 1 before any
  released or product record existed and additionally binds the exact
  assurance/admission schema and validator blobs. Its semantic SHA-256 is
  `e032b9a857baf5a92e4e84db271f792fc1ec76fc9dc218616a2c335bde25d9f0`;
- a version-neutral record/dependency/admission graph engine. The legacy
  claim-state adapter delegates its dependency graph to that engine while a
  frozen reference implementation reproduces the exact legacy edge document;
  the complete existing claim-state tests remain unchanged in result;
- content-bound successor assurance and candidate admission receipts. Fresh
  assurance replays the complete E3 package and typed support; one manifest
  closes every record dependency and canonically accounts for receipts and
  edges. Identical E3 replay may be reused only inside one transaction under
  identical runtime, package, expected-E3, component, route, and assurance
  bindings; and
- a native Fibonacci subject-plus-context vertical whose Python, Julia, and
  reference replay passes. Missing E3/checker/component/dependency, runtime or
  scope substitution, incomplete closure, reversed/cyclic edge claims,
  legacy reinterpretation, authority/path leakage, and operational-failure
  misclassification all fail closed or remain typed non-verdicts as
  appropriate.

This closes candidate support, assurance, and dependency-closed admission for
the two support-record families. Candidate successor claim, common
state/assembly, and the complete frozen legacy state/assembly/no-write
differential now pass, but none of them establishes released admission. Exact
RuntimeContract/component remint, the real A1 N/F/R successor-session vertical,
guarded-writer integration, migration, frozen large-witness qualification,
immutable release, and product activation remain open.

## Required evidence before immutable release

1. frozen successor runtime-contract, claim-contract, support, assurance, and
   admission schemas and exact registry bindings;
2. byte-exact differential replay of every existing legacy
   claim/state/assembly fixture;
3. adversarial support-record dependency, collision, scope, component,
   evidence, and typed-failure controls;
4. one complete A1 N/F/R successor-record vertical differential;
5. common assembly and single guarded-writer proposal controls over the exact
   admitted support closure;
6. frozen rank-31 component-bound replay and the complete 115-ring plus
   affected F/R differentials;
7. item-accounted migration, source-firewall, source-blind genesis, privacy,
   reference, and complete affected regression gates; and
8. a separate human immutable-rule release decision inspecting the frozen
   bytes and activation diff.

Until all gates close and the later release decision is accepted, every new
record and adapter has no writer or product authority.
