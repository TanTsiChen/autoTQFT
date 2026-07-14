# Write Protocol and Integrity

Status: normative design specification  
Scope: durable ingestion, concurrency, ordering, publication, recovery, and
preservation of the autoTQFT knowledge base

## 1. Purpose

This document defines implementation-neutral guarantees for every authoritative
write. It does not choose a database, object store, queue, hash algorithm, or
transaction engine. An implementation MAY distribute these roles physically,
but it MUST preserve the logical guarantees below.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are
normative. Schema-valid ingestion is not scientific verification; it only makes
a well-formed record durable.

## 2. Atomic write unit

Every authoritative mutation is submitted as a `WriteIntent`:

```text
WriteIntent
  protocol_version
  operation_id
  actor_ref
  submitted_at
  expected_heads[]                # omitted only when no named head is mutated
  artifact_registrations[]
  immutable_record_assertions[]   # claims, runs, relations, reviews
  events[]
  dependency_edges[]
  snapshot_publications[]
  request_digest
```

One accepted intent produces one durable `CommitReceipt` containing its
`operation_id`, request digest, commit identifier, ledger cutoff, record IDs,
and resulting heads. The following MUST be atomic from a reader's perspective:

1. all new metadata records and events become visible;
2. all referenced artifact bytes are durably available or explicitly governed
   external references are resolvable;
3. all dependency edges become traversable; and
4. every named-head update in the intent takes effect.

Either all four occur or none occur. Scientific computation and large artifact
upload MAY happen before the transaction. Implementations without cross-store
transactions MUST use staging plus a durable commit marker, or an equivalent
protocol, so that uncommitted blobs and metadata are invisible to authoritative
queries.

`request_digest` is computed over the canonical `WriteIntent`, excluding the
digest field itself. Its canonicalization rule is part of the protocol version.

Any intent that mutates a named head MUST supply its expected current value,
including an explicit absent/genesis value when creating the head. An intent
that does not mutate a named head MAY omit `expected_heads`.

Validation before commit MUST check schema versions, canonical digests,
authorization, referenced IDs, relation domain/range rules, required provenance,
profile/policy existence, and declared head preconditions. A failed validation
produces no ledger event that looks like a successful scientific write; the
attempt MAY be retained in a separate operational audit log.

## 3. Idempotency and concurrent writers

`operation_id` is a caller-generated, globally unique idempotency key.

- Repeating an ID with the same `request_digest` MUST return the original commit
  receipt without creating new records or events.
- Repeating an ID with different content MUST fail as an idempotency conflict.
- A client that receives an uncertain response MUST query by `operation_id`
  before retrying with any new ID.

Artifact registration is additionally idempotent by canonical content digest.
Equal artifact digests reuse the immutable payload record; they do not merge
entities, presentations, proposals, or provenance events.

Concurrent changes to a named collection head, registry head, or published-view
head MUST use an expected-parent or equivalent compare-and-swap precondition.
Two valid competing updates may produce staged candidate successors, but only
the compare-and-swap winner becomes authoritative in that attempt. The loser
receives a head conflict and remains staged or is resubmitted explicitly against
the new parent; it MUST NOT silently overwrite the winner. Conflict resolution
is a later, attributed write.

Concurrent agents that submit the same candidate bytes therefore share one
artifact while retaining distinct proposal or provenance records when those
assertions differ. Implementations MUST NOT rely on process-local locks for this
guarantee.

## 4. Ledger ordering and historical cutoffs

Each successful commit receives a durable position in one logical total order.
The ordering token MAY be a monotonic sequence, consensus position, or another
implementation-specific value, but it MUST be:

- unique within the ledger identity;
- stable after acknowledgement;
- comparable without wall-clock time; and
- included in the commit receipt.

Wall-clock timestamps are provenance and MUST NOT define ledger order. Events in
one atomic commit share a cutoff and use deterministic intra-commit ordering when
order matters. Corrections are later commits; backdated insertion is forbidden.

A historical cutoff is identified by the ledger identity and inclusive commit
position. A historical query MUST evaluate only records visible at that cutoff
and MUST resolve the exact profile, policy, vocabulary, and view-definition
versions requested. A mutable alias such as `latest` MUST return the concrete
cutoff it resolved.

The ledger MUST be tamper-evident through hash-linked commits, signed/checkpointed
roots, an equivalently auditable log, or a stronger mechanism. Integrity checks
must be able to detect removal, reordering, or modification of committed events.

## 5. Snapshot publication

A collection or published catalog snapshot is created in two phases:

1. build and validate a canonical `CollectionManifest` referring only to already
   committed records, with exact member roles, parent snapshot, policies, and
   source cutoff;
2. atomically register the manifest, append its publication event, and advance
   the named head subject to the expected-parent precondition.

Failure before the publication commit leaves the previous head unchanged. A
published manifest and its membership are immutable.

A published catalog snapshot MUST additionally bind its view-definition version,
aggregation, review, evidence-validity, and current-policy-coverage policies,
profile versions, ledger cutoff, ordered result digest, and generation-engine
version. Rebuilding it from the declared inputs MUST reproduce the same
canonical result or raise an integrity incident.

Withdrawing or correcting a snapshot appends a new event and normally publishes
a successor. It never rewrites the old manifest.

## 6. Referential and semantic integrity

At commit time:

- every artifact, claim, evidence, run, profile, policy, actor, and dependency
  reference MUST resolve to an object visible in the same transaction or an
  earlier cutoff;
- a claim MUST conform to the canonical envelope and a registered outcome
  scheme;
- evidence types MUST be permitted by the referenced proposition/profile;
- relation endpoints MUST satisfy the registered domain and range;
- derived records MUST declare direct dependencies;
- collection members MUST identify exact versions, not mutable names; and
- cycles MUST be rejected for relation types declared acyclic. Other cycles are
  allowed only when their registered semantics permit them.

For a run-produced `ScientificClaim`, commit validation MUST enforce the
claim--run closure defined in `CORE_MODEL.md`: the referenced
`ExecutionRunRecord` is the producer; method/producer semantics agree; declared
subjects occupy allowed declared input/output roles; pre-existing dependencies
are declared run inputs; every ordinary `evidence_ref` is a role-appropriate
run input or output; newly produced object/value, certificate, report, and
assessment artifacts are declared run outputs; and the proposition schema
permits each reference role. Pre-existing evidence that supplies a logical
premise is also a declared dependency. Reference existence alone is
insufficient.

For a `STRUCTURED_VALUE_ASSERTION` about `TopologicalData`, the exact data digest
MUST occur in `object_refs_or_exact_value`, the claim's `run_ref` MUST identify
the producing run, and that run MUST list the digest in
`output_artifact_refs`. Equivalent closure rules apply to other registered
derived-value artifact families.

For a compiler-conformance proposition, the claim subjects MUST include the
exact `HamiltonianSpec` and `CompiledHamiltonian` digests. The claim's
`method_ref` MUST identify the conformance checker or inference procedure run,
not the compiler being checked. The `CompiledHamiltonian` and
`ImplementationConformanceReport` MUST separately bind the compiler/backend
release and compilation-run provenance, and the report MUST be an output of the
referenced implementation-checking run. The claim's quantifier scope MUST cover
the declared size, geometry, boundary, parameter, and convention domain. A
numerical-run admission check MUST reject a conformance claim whose subjects,
scope, compiled digest, report, or provenance bindings do not match the
compiled artifact and run specification being admitted.

An entity alias, preferred name, or view cache may be unavailable without
breaking a claim. Loss, quarantine, or legal removal of evidence is different:
the reference and tombstone remain, availability is recorded, and impact
analysis identifies every dependent record.

Schema validation MUST NOT claim that equations, proofs, Hamiltonians, numerical
convergence, or physical interpretations are scientifically correct. Those are
separate claims produced by the appropriate evidence path.

## 7. Canonical bytes and content hashing

An artifact digest MUST be computed over a domain-separated canonical envelope:

```text
artifact-type identifier and version
+ canonicalization-spec identifier and version
+ canonical payload bytes
```

Mutable storage location, display name, ingestion time, and later annotations
MUST NOT affect artifact identity. Scientifically meaningful conventions,
embeddings, units, bases, ordering, and boundary conditions MUST be inside the
canonical payload or an immutable referenced artifact.

Each artifact schema MUST define canonical bytes completely, including as
applicable:

- Unicode normalization and text encoding;
- map-key order, array order, absent versus null fields, and duplicate-key
  rejection;
- canonical integers, reduced rationals, and prohibition of decimal surrogates
  for exact values;
- algebraic-number fields, isolating data, chosen embeddings, and conjugation;
- tensor index order, dimensions, sparse-entry order, zero representation, and
  basis conventions;
- floating-point width, byte order, signed zero, infinities, and NaN policy for
  genuinely numerical artifacts; and
- deterministic archive member paths and metadata when a payload is a bundle.

Conforming independent implementations MUST produce identical bytes. Filenames,
pretty-printed JSON, plots, and rounded decimal renderings are not canonical
scientific payloads.

The digest format and algorithm are versioned and SHOULD support algorithm
migration without changing old references. A suspected collision or canonicalizer
disagreement MUST quarantine the write; it MUST NOT silently alias the records.
Semantically equivalent but byte-distinct presentations retain distinct hashes
unless a separate certified relation connects them.

## 8. Backups, audit, and retention

Durability policy MUST cover artifact bytes, canonical record envelopes, the
ledger, registry/profile/policy versions, collection manifests, view definitions,
and the metadata needed to verify attestations. Each deployment MUST publish its
backup frequency, recovery-point objective, recovery-time objective, geographic
or failure-domain assumptions, and encryption/key-recovery policy.

Backups MUST be immutable or equivalently protected from ordinary writer
credentials. Restore drills SHOULD occur regularly and MUST verify more than file
presence. A restored system must pass:

1. artifact digest verification;
2. ledger ordering and tamper-evidence verification;
3. full referential-integrity traversal;
4. deterministic rebuilding of selected catalog views and snapshots; and
5. replay of a risk-based sample of exact and numerical claims.

Periodic online audits MUST perform the same checks incrementally and create an
incident record for discrepancies.

Committed evidence referenced by a non-tombstoned claim MUST be retained.
Uncommitted staging objects may be garbage-collected after the documented retry
window. Derived caches may be discarded only when they are not the sole evidence
and can be regenerated from retained, versioned inputs. Legal, privacy, or
security deletion uses an authorized event and a tombstone whenever permitted;
it never silently removes ledger references.

## 9. Failure recovery

Recovery behavior is phase-specific:

- **Before commit:** staged data may be resumed or discarded; no authoritative
  query observes it.
- **Commit outcome unknown to the client:** recover the original receipt by
  `operation_id`; do not create a second logical write.
- **Head conflict:** retain the proposed manifest or intent as an uncommitted
  candidate and require an explicit retry against the new parent.
- **Artifact missing or corrupt after commit:** quarantine affected current
  views, record the availability incident, restore from a verified replica or
  backup, and traverse dependents. Never replace bytes under the old digest.
- **Ledger inconsistency:** stop authoritative publication, preserve forensic
  state, restore to a verified checkpoint, and append recovery records only
  after the trustworthy prefix is established.
- **Checker or referenced policy defect:** append a defect and impact-assessment
  event, move affected evidence validity to `UNDER_REVIEW`, and use
  `INVALIDATED` only when the assessment establishes that the evidence path is
  unsound. Do not edit old asserted outcomes.
- **New profile, policy, catalog, or hypothesis-set version:** leave evidence
  validity unchanged, set current-policy coverage to
  `NOT_EVALUATED_UNDER_CURRENT_POLICY` where appropriate, and schedule a new
  evaluation if a current view requires one.
- **Revalidation execution failure:** record its run status and retry policy. It
  is not a contradiction or refutation unless a completed run supplies valid
  contrary evidence.

Materialized views, search indexes, queues, and reports are disposable
projections. They MAY be rebuilt after failure and MUST NOT be used to reconstruct
missing primary claims or evidence unless they independently satisfy the same
canonical and provenance requirements.

## 10. Conformance requirements

Before an implementation may publish authoritative records, its conformance
suite MUST demonstrate:

- all-or-nothing visibility across each atomic write unit;
- identical retry receipts and rejection of mismatched idempotency reuse;
- deterministic resolution of concurrent head updates without lost writes;
- stable historical queries at recorded cutoffs;
- rejection of dangling or type-invalid references;
- rejection of claims bound to unrelated runs, evidence, output artifacts, or
  out-of-scope Hamiltonian conformance claims;
- cross-implementation canonical-byte and digest agreement;
- snapshot rebuild equality;
- detection of deliberately corrupted artifacts and ledger segments; and
- successful backup restoration and dependency-aware failure recovery.

Any unsupported guarantee MUST fail closed and keep the attempted write outside
authoritative views.
