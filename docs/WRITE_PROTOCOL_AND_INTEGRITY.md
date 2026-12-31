# Write Protocol and Integrity

**Audience:** knowledge-base, storage and integrity contributors
**Status:** draft future design; no write protocol has been released

<details>
<summary><strong>Contents</strong></summary>

- [1. Purpose](#1-purpose)
- [2. Atomic write unit](#2-atomic-write-unit)
- [3. Idempotency and concurrent writers](#3-idempotency-and-concurrent-writers)
- [4. Ledger ordering and historical cutoffs](#4-ledger-ordering-and-historical-cutoffs)
- [5. Snapshot publication](#5-snapshot-publication)
- [6. Referential and semantic integrity](#6-referential-and-semantic-integrity)
  - [6.1 Proposal, deliberation, and partial-task writes](#61-proposal-deliberation-and-partial-task-writes)
  - [6.2 Raw artifacts and bounded projections](#62-raw-artifacts-and-bounded-projections)
- [7. Canonical bytes and content hashing](#7-canonical-bytes-and-content-hashing)
- [8. Backups, audit, and retention](#8-backups-audit-and-retention)
- [9. Failure recovery](#9-failure-recovery)
- [10. Conformance requirements](#10-conformance-requirements)

</details>

Current research retains complete proof and category results directly through
their [scientific owners](ARCHITECTURE.md#one-complete-category-through-the-actual-owners).
The old `kb-entry` ingestion/index stack is retired; the
[debug KB](../kb/README.md) preserves its original data and dispositions, not a
live writer. ADRs 0014/0015 and the later normalized-claim decisions preserve
their accepted product requirements at their stated scope. This draft does not
reactivate their retired implementations.

Implementation checkpoints for earlier transaction, causal-product, and
comparison candidates are historical evidence, not authority for this
contract. Current implementation state and execution order are owned by
[Project status](../STATUS.md) and the [roadmap](ROADMAP.md). No retained
candidate releases a writer, product view, admission rule, or database merely
by satisfying a subset of the future invariants below.

**Purpose:** explore durable-write invariants without selecting an implementation

Scope: durable ingestion, concurrency, ordering, publication, recovery, and
preservation of the autoTQFT knowledge base

For the current theory chain, use the existing boundaries:

- `evidence.category_record.retain` publishes one complete `CATEGORY.json`;
  its `reopen` checks the original record without running today's verifier or
  producer. `evidence.category.read` selects current or necessary original
  formats for public consumption. This includes the full proved N/F
  parent of a checked R child, not just the child's direct references. Retention
  also preserves typed negative/operational outcomes; only `read` exports a
  complete positive category.
- `evidence.construction` optionally retains original useful construction
  information beside a complete positive proof, without duplicate N/F/R.
  Identity remains a separate scoped result, not a retention prerequisite.
  `evidence.finite_symmetry` is only a reader for original compact archives;
  new executions do not use that retired writer or infer missing proof bytes.
- `evidence.scalar_batch` retains a complete solver return, including its
  occurrence denominator and witnesses, before selection. It is not a category
  validity or coverage verdict.

These distinct scientific responsibilities do not require a common
`WriteIntent`, admission-envelope service, global ledger, signature system or
task registry. The field lists and protocol below are unselected product
designs, not instructions to wrap the current owners. Current schema and byte
bindings remain authoritative for their actual formats. The
[first matrix release](ROADMAP.md#first-matrix-research-release) and
[retention policy](guides/execution.md#close-completed-work-without-retaining-every-working-copy)
do not require every temporary output, source checkout or historical protocol
to be preserved indefinitely.

References below to privacy admission describe a possible future artifact or
database boundary. They do not extend the repository scanner, whose narrow
scope is owned by
[PRIVACY_AND_INFORMATION_POLICY.md](PRIVACY_AND_INFORMATION_POLICY.md).

## 1. Purpose

This document explores guarantees for a future authoritative product writer.
It does not choose a database, object store, queue, hash algorithm or transaction
engine. At a selected product increment, preserve the applicable scientific
and durability guarantees through the simplest adequate implementation;
the proposed control records are not separately required software layers.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are
design intent in this draft. They are binding only where a committed validator,
hook or gate enforces them; versioned schema releases occur through the
rule-evolution gate. Schema-valid ingestion is not
scientific verification; it only makes a well-formed record durable.

`CommitReceipt` in this document always means a knowledge-ledger atomic-write
receipt. It is not a Git commit, push result, CI result, or software release;
repository operations are governed separately by
[REPOSITORY_GOVERNANCE.md](REPOSITORY_GOVERNANCE.md).

## 2. Atomic write unit

Every authoritative mutation is submitted as a `WriteIntent`:

```text
WriteIntent
  protocol_version
  operation_id
  actor_ref
  submitted_at
  destination_surface_and_profile_ref
  authority_base_cutoff
  authority_read_set_and_expected_heads[]
  expected_heads[]                # omitted only when no named head is mutated
  artifact_registrations[]
  immutable_record_assertions[]   # claims, runs, relations, reviews
  events[]
  dependency_edges[]
  snapshot_publications[]
  information_classification_inputs[]  # existing refs or canonical proposals
  request_digest
```

One accepted intent produces one durable, versioned `CommitReceipt` for the
exact admitted envelope and assigned ledger commit. The following MUST be
atomic from a reader's perspective:

1. all new metadata records and events become visible;
2. all referenced artifact bytes are durably available or explicitly governed
   external references are resolvable;
3. all dependency edges become traversable;
4. system-generated classifications and privacy-admission receipts cover every
   new subject and bundled member for the declared destination; and
5. every named-head update in the intent takes effect.

Either all five occur or none occur. Scientific computation and large artifact
upload MAY happen before the transaction. Implementations without cross-store
transactions MUST use staging plus a durable commit marker, or an equivalent
protocol, so that uncommitted blobs and metadata are invisible to authoritative
queries.

`request_digest` is computed over the canonical `WriteIntent`, excluding the
digest field itself. Its canonicalization rule is part of the protocol version.
Privacy receipts are deliberately absent from the intent and its digest: they
are generated only after the exact request digest exists and bind that digest,
so no receipt-ID/request-digest content cycle is possible.

After privacy admission, the trusted writer constructs:

```text
AdmittedWriteEnvelope
  envelope_schema_id_and_version
  write_intent_content_ref
  write_request_digest
  privacy_admission_receipt_bindings[]
    receipt_ref
    receipt_content_digest
  admission_control_metadata_profile_basis
  envelope_digest
```

`write_intent_content_ref` resolves to the exact canonical intent bytes; the
envelope never nests or copies an intent whose fields could evade admission.
The envelope is system-created and cannot change the intent's scientific
payload, destination, classification inputs, expected heads, or request digest.
`envelope_digest` is domain-separated and computed over every preceding
envelope field, including the ordered receipt IDs and exact receipt content
digests, while excluding only itself. The covered classifications and receipts
may be created in the same atomic transaction as their subjects. They are
visible together or not at all.

Any intent that mutates a named head MUST supply its expected current value,
including an explicit absent/genesis value when creating the head. An intent
that does not mutate a named head MAY omit `expected_heads`. Every intent still
declares the authority-policy, classification, endpoint, risk, waiver, and
approval heads whose current values authorize the new write in
`authority_read_set_and_expected_heads`. Immediately before atomic visibility,
the writer revalidates that read set, expiry conditions, and eligibility against
the current serializable governance snapshot. A historical cutoff may explain
or replay an old decision but cannot by itself authorize a new write after a
relevant head changed.

Validation before commit MUST check schema versions, canonical digests,
authorization, referenced IDs, relation domain/range rules, required provenance,
profile/policy existence, declared head preconditions, classification scope,
destination compatibility, privacy scanner identities, and admission-receipt
closure. Each new payload field or archive member must be covered by a matching
classification and a `PrivacyAdmissionReceipt` whose decision is exactly
`ADMIT`; `REJECT` and `QUARANTINE` receipts cannot satisfy an authoritative
intent. A receipt for another request digest, destination, subject content,
policy, scanner version, or member scope is invalid.

The classifications, receipts, and envelope *framing fields* used to enforce
this gate are not recursively included in their own subject closure. The
referenced `WriteIntent` and its ordinary payloads remain fully covered by the
receipts. The framing records MUST conform to the closed, versioned
`AdmissionControlMetadataProfile` defined by PRIVACY: only canonical enums,
logical IDs, digests, admitted refs, bounded timestamps, redacted decision
metadata, and role-constrained references to exactly digest-bound subjects and
controls in the same `AdmittedWriteEnvelope` are allowed; arbitrary or
unresolved cross-envelope refs, text, raw paths, matched values, and
unrestricted evidence are forbidden. The profile and deterministic scanner
validate the control metadata itself. Expanding that profile is a
privacy-contract change with adversarial self-admission tests, not an
implementation shortcut.

A failed validation produces no ledger event that looks like a successful
scientific write; the attempt MAY be retained in a separate privacy-admitted
operational audit log.

After admission and before atomic visibility, the writer allocates the commit
position and constructs the closed ledger frame:

```text
LedgerCommitFrame
  schema_id_and_version
  ledger_identity
  ledger_commit_id
  previous_ledger_commit_id_or_genesis
  ledger_cutoff
  admitted_write_envelope_digest
  committed_record_digest_manifest
  named_head_transition_manifest
  writer_attestation
```

`ledger_commit_id` is the registered domain-separated digest of every canonical
frame field except itself and `writer_attestation`; the attestation covers that
ID plus the domain-separated canonical frame fields excluding
`writer_attestation`, in the registered order. The committed records and head
transitions therefore cannot change without changing the ledger commit ID. The
frame is the durable commit marker and participates in the tamper-evident chain;
no receipt is hashed back into this frame.

After that commit succeeds, the writer deterministically returns:

```text
CommitReceipt
  schema_id_and_version
  ledger_identity
  ledger_commit_id
  operation_id
  write_request_digest
  admitted_write_envelope_ref
  admitted_write_envelope_digest
  privacy_admission_receipt_bindings[]
  admission_control_metadata_profile_basis
  ledger_cutoff
  committed_record_ids[]
  resulting_named_heads[]
  receipt_digest
  writer_attestation
```

`receipt_digest` excludes itself and `writer_attestation` and covers every other
field in canonical order; the attestation covers the receipt digest and exact
`ledger_commit_id`. The receipt is a durable canonical WRITE control record,
not an input to the ledger frame and not a scientific artifact. It binds which
of potentially several admission envelopes for the same request actually
committed. `LedgerCommitFrame` and `CommitReceipt` are generated only by the
trusted writer after admission-dependent fields are known, so both must satisfy
the closed `AdmissionControlMetadataProfile`; neither may contain free-form
diagnostics or physical locators. Reconstructing the receipt from the immutable
frame and envelope MUST reproduce the same canonical fields and digest.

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
mathematical profiles and the method-assurance profile match the run and
epistemic route; a profile requiring machine assurance has a mandatory
`MethodAssuranceEvidence`, while an absent reference is accepted only for an
explicitly unassured profile/epistemic route that no machine-authoritative view
may admit; any present assurance evidence binds the exact claim statement,
outcome, profiles, method, evaluator identities, and required replay runs and
satisfies its profile's aggregation rule; all assurance-role artifacts occupy
declared run roles; subjects occupy allowed declared input/output roles;
pre-existing dependencies are declared run inputs; every ordinary
`evidence_ref` is a role-appropriate run input or output; newly produced
object/value, certificate, report, and assessment artifacts are declared run
outputs; and the proposition schema permits each reference role. Pre-existing
evidence that supplies a logical premise is also a declared dependency.
Reference existence alone is insufficient.

For a run-produced `STRUCTURED_VALUE_ASSERTION` about `TopologicalData`, the
exact data digest MUST occur in `object_refs_or_exact_value`, the claim's
`run_ref` MUST identify the producing run, and that run MUST list the digest in
`output_artifact_refs`. Equivalent closure rules apply to other registered
run-produced derived-value artifact families. Human or literature assertions
use their own epistemic class and evidence without a fictional run; they require
a separate admitted import/derivation and replay run before a corresponding
claim may enter the strict machine-exact view.

For a compiler-conformance proposition, the claim subjects MUST include the
exact `HamiltonianSpec` and `CompiledHamiltonian` digests. The claim's
`method_ref` MUST identify the conformance checker or inference procedure run,
not the compiler being checked. The `CompiledHamiltonian` and
`ImplementationConformanceReport` MUST separately bind the compiler/backend
release and compilation-run provenance, and the report MUST be an output of the
referenced implementation-checking run. The claim's subject/domain scope and
logical quantifier MUST cover the declared size, geometry, boundary, parameter,
and convention domain. A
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

An `AcceptanceRecord` MUST enumerate every required gate and role-bind that
gate's `EvaluationIdentity`, expected-output contract, observed artifacts, runs
or receipts, evidence validity and availability, and explicit result. One
immutable attempt is accepted only when every required gate has
identity-matching affirmative evidence at its recorded cutoff. Current live
eligibility is re-derived from that record plus later validity, availability,
privacy, release, exposure, risk-control, waiver, approval, and policy events.
Missing, empty, skipped, stale-at-attempt, unavailable, unparsable,
cross-paired, or wrong-identity results cannot default to acceptance.

### 6.1 Proposal, deliberation, and partial-task writes

One LLM or other proposal invocation may commit its safe input references,
outputs, provenance, and `ExecutionRunRecord` atomically without waiting for an
entire multi-call task. The parent task or batch is a separate versioned
manifest whose completion assertion depends on every required call, chunk,
continuation, critique, and selection step. A provider finish signal, a
successfully committed partial output, or the existence of one selected winner
MUST NOT mark that parent task complete.

Externally interrupted or resource-limited partial outputs MAY be retained as
proposal artifacts and fed independently to an applicable verifier when
structurally valid. Their unfinished remainder, run status and missing coverage
remain explicit, and they cannot support a task- or search-completeness claim.
The project does not intentionally clip records, memory, prompts or inputs to
fit a convenience limit. Omitting planned calls for cost changes the task
specification rather than completing the old one; such a change requires a new
version and preserves the unfinished predecessor.

Prompt, response, tool trace, retrieved context, and diagnostic payloads pass
the same privacy, information-classification, and egress/admission controls as
other artifacts before durable commit. Credentials and prohibited operational
context are never made durable merely for provenance. Raw and redacted views
must remain distinguishable without weakening claim--run closure.

### 6.2 Raw artifacts and bounded projections

Privacy-admitted raw scientific output MUST be committed non-lossily whenever
it is the evidence for a claim or is needed to reproduce a registered
extraction, analysis, or certificate. Large payloads are streamed or staged
into artifact storage rather than retained only in process memory or replaced
by a truncated log. Evidence that cannot pass admission cannot support an
authoritative claim merely to satisfy retention.

A `ProjectionArtifact` records:

```text
source_artifact_digests[]
projection_spec_and_version
selected_ranges_or_fields
omitted_content_summary
output_digest
intended_consumer_and_information_class
```

Previews, plots, summaries and redacted views are projections. They MAY select
declared fields for a purpose that does not depend on the omitted material, but
the complete source and a lossless route back to it remain available. When an
LLM or other consumer needs complete coverage, use retrieval, streaming or an
exhaustive chunk manifest and multiple calls rather than clipping its prompt or
input. Deleting a rebuildable projection does not affect source evidence;
losing the source cannot be repaired from a lossy projection.

## 7. Canonical bytes and content hashing

Current formats have explicit, different byte contracts. For example,
`evidence.reference.build` binds the payload's byte count and SHA-256 along with
its schema and ID; `verification.receipt` and retained category results define
their own domain-separated document identities. Do not replace these bindings
with the proposed generic formula below, add current-source/version locks or
remint completed results to match a design document. A byte address is not a
proof or mathematical identity; repeated validation inside one checked operation
needs a concrete scientific or mutable-input reason.

Current theory JSON preserves opaque string code points, not Unicode
normalization forms. The Python/Julia codecs no longer reject decomposed text;
all previously admitted canonical byte vectors and identities are unchanged.
This corrects the NFC precondition recorded in the historical ADR 0023, without
reminting its existing evidence or imposing an identity envelope on ordinary
mathematical input. Finite research metadata and exact mathematical values have
different field owners; exact-number restrictions do not apply to timings or
ordinary research parameters. Original source-path rules remain separate.

For a future artifact format that explicitly adopts this proposal, its digest
would be computed over a domain-separated canonical envelope:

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

- UTF-8 encoding and preservation of opaque string code points (no silent
  normalization of labels or descriptive text);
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

Privacy-admitted committed evidence referenced by a non-tombstoned,
currently-replayable claim MUST be retained.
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
- **Future product task restart:** reconstruct authority, task identity,
  permissions, completed outputs, and remaining obligations from durable typed
  records. Discard or quarantine stale process-local objectives, session
  summaries, scratch state, and incompatible checkpoints. A resumed task cannot
  publish until its input and policy identities are revalidated.

This proposed product-task protocol does not govern ordinary completed-category
reads. Current computation resume is limited to the separately documented
whole validated attempt units; it cannot invalidate or rewrite a completed DB
merely because source or environment has changed.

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
- rejection of missing, empty, stale, skipped, or wrong-identity gate evidence;
- cross-implementation canonical-byte and digest agreement;
- preservation of raw evidence when logs and human/LLM projections are bounded;
- snapshot rebuild equality;
- detection of deliberately corrupted artifacts and ledger segments;
- successful backup restoration and dependency-aware failure recovery;
- cold-restart and partial-write recovery without stale authority; and
- end-to-end enforcement by every real CLI, API, import, migration, and
  publication entry path.

Any unsupported guarantee MUST fail closed and keep the attempted write outside
authoritative views.
