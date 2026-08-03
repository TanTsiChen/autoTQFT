# Successor reference and replay-complexity pre-audit — 2026-08-01

## Question and status

This pre-audit asks whether the candidate solver/verifier boundary can remain
high-throughput after verified proposals enter admission, state, assembly, and
the future guarded writer.  It was triggered by the real A1 level-1 successor
vertical and by review of the exact computation graph.  It changes no identity
rule, scientific proposition, verifier, admission authority, writer, database,
or release status.

The conclusion is twofold:

1. ADR 0039's typed proposal/receipt path correctly removes repeated category
   algebra when a proved parent is consumed by a dependent child or a C7/C8
   certifier.
2. The candidate successor Atlas persistence path still uses recursively
   expanded complete-envelope references.  Its physical DAG codec stores each
   envelope once, but canonical identity computation continues to traverse the
   repeated *logical* expansion.  This is an algorithmic scaling wall before a
   production writer, not a reason to weaken validation.

The scientific lead accepted the audited compact-closure direction as `CR-1`
in [ADR 0040](../decisions/0040-closed-artifact-reference-and-exact-byte-closure.md).
The acceptance authorizes only a candidate manifest, resolver, and adversarial
evidence.  The existing candidate objects remain valuable fresh-replay and
byte-differential oracles; immutable release and writer/product activation
remain deferred.

## Scientific invariants

Any correction must preserve all of the following:

- exact canonical bytes, duplicate-key rejection, and the full value language;
- every raw presentation, origin, proposition, receipt, dependency, evidence
  artifact, implementation binding, runtime binding, and component closure;
- collision qualification by exact bytes after an address hit;
- dependency-closed replay and fail-closed behavior for missing artifacts;
- distinct presentation, category-equivalence, admission, and product roles;
- the required independent implementation and fresh release replay;
- complete family accounting whenever the selected claim is a census; and
- `UNRESOLVED` or an operational failure, never a scientific verdict, when the
  required byte closure cannot be resolved.

Neither runtime nor memory is a theorem parameter.  This audit does not propose
a resource cutoff, a smaller proposition, heuristic pruning, or time-for-space
substitution.

## Computation-graph evidence

### Algebra replay in the real A1 successor vertical

The static call graph of `atlas_support_admission_v2_test.py`, together with its
native replay counters, implies the following executions in one full test:

| Test segment | E3 based-ring replay | F Julia kernel | R Julia kernel | Why it exists |
|---|---:|---:|---:|---|
| fixture construction | 1 | 0 | 0 | construct the exact starting support |
| standalone v1 subject/relation admission and context manifest | 3 | 0 | 0 | exercise independent public entrypoints |
| direct F/R resolution | 0 | 1 | 1 | construct the two direct results |
| support-v2 construction | 0 | 1 | 1 | fresh replay of each supplied direct result |
| standalone F/R assured admission | 2 | 1 | 1 | fresh public admission oracles |
| mixed-manifest mint plus separate validation | 2 | 2 | 2 | two independent public manifest transactions |
| one successor validation session | 1 | 1 | 1 | each unique support proposition once |
| unrelated-dependency adversarial transaction | 1 | 0 | 0 | prove exact closure rejection |
| **Total test execution** | **10** | **6** | **6** | includes deliberate differential/adversarial work |

These totals describe a strict integration test, not the intended production
hot path.  Several repetitions deliberately preserve standalone fresh-replay
oracles.  Repeating the same implementation is not independent evidence, and a
production transaction must not reproduce the full test topology.

The implemented ADR 0039 path already demonstrates the correct algebraic
boundary:

- one primary F receipt contains C4;
- one dependent R receipt consumes that proved F parent and checks only its
  exact parent binding plus C5;
- pair, family, coverage, emptiness, quotient, and terminal-accounting
  certifiers consume frozen parent receipts instead of rerunning one-object
  validity; and
- state and assembly consume receipts and invoke no category algebra.

The remaining replay work is to make the ordinary production orchestrator use
that path consistently.  The standalone entrypoints remain separate scientific
oracles and release-replay surfaces.

### Logical reference expansion after category algebra

`canonical-identity-reference@v1` contains the referenced complete canonical
identity.  Successor records then compose these references repeatedly:

1. support records retain artifacts, propositions, evidence, components, and
   dependencies;
2. assurance bundles retain the target record and a support-item index;
3. receipts retain both the target record and assurance;
4. manifests retain all receipts and dependency edges;
5. state rows retain records, receipts, and dependencies; and
6. assembly retains the manifest, state, histories, conflict groups, and a
   physical bundle of the same closure.

Python object sharing makes the in-memory value a DAG.  Exact JSON semantics,
however, expand every reference occurrence.  Streaming hashing avoids one large
temporary byte string but still traverses every logical occurrence.  The
physical `atlas_claim_bundle` correctly interns envelopes for storage, yet the
bundle itself is later embedded in an assembly identity whose other fields
again retain expanded references.  Physical deduplication therefore does not
repair the logical hashing complexity.

During the real A1 vertical, the process remained in Python at approximately one
fully occupied core after all external file descriptors and Julia children had
closed.  A short non-mutating sample was dominated by Python evaluation,
Unicode joining/copying, canonical string iteration, memory movement, and
SHA-256.  After more than five hours it remained active at roughly 0.9 GiB RSS.
This is diagnostic evidence, not a timeout or a scientific failure.  It is
consistent with repeated canonical expansion and establishes that the
post-algebra record path requires redesign before high-throughput production.

## Why local streaming substitutions are insufficient

Changing every `canonical_json` call to an iterative stream would preserve
bytes, but it would not change the number of logical occurrences traversed.
Comparator-based streaming sorts may also revisit each value `O(log n)` times
instead of materializing one transient sort key.  That can trade time for
space, which the project explicitly rejects as a default optimization strategy.

Safe local improvements remain useful where they remove a repeated traversal
or snapshot while preserving exact bytes.  They cannot make a recursively
expanded persistence identity scale with the number of distinct DAG nodes.

## Versioned design choices

### A. Keep expanded-envelope identity semantics

This preserves every current candidate ID.  Memoization and streaming can
reduce constants, but exact hashing and wire output remain proportional to the
expanded logical tree rather than the distinct scientific DAG.  It therefore
does not close the production scaling wall.

### B. Versioned compact artifact references plus a closed artifact manifest

Each CR-1 record candidate retains a compact reference containing at least
the typed artifact identity, schema/media type, exact byte count, and SHA-256.
The record identity would bind those reference fields.  A separate immutable
closure manifest enumerates every reachable artifact identity exactly once and
binds every typed dependency occurrence.  Repeated roles and origins remain
explicit even when they point to the same artifact.  A process-local resolver
or guarded writer would:

1. resolve every reference to exact bytes;
2. check byte count and digest;
3. use the released profile registry to validate the artifact's actual format;
4. for exact-JSON profiles only, reject duplicate keys and noncanonical bytes;
5. validate the resolved document's own identity where its profile requires it;
6. compare exact bytes after every equal-address hit;
7. validate complete dependency closure and typed occurrence roles; and
8. persist artifacts before publishing the root manifest.

An unavailable or unequal artifact fails closed.  A digest is a lookup aid and
integrity check, never an equality oracle, category identity, or scientific
verdict.  Exact bytes remain the authority.  The current ADR 0039
`scientific-artifact-reference@v1` and process-local resolved capabilities
already implement this boundary for solver proposals and verification
receipts.

This option changes successor record identities and therefore requires a new
versioned rule; it must never reinterpret candidate v1 IDs.  It improves time,
memory, and durable size together because data are stored once rather than
discarded or recomputed.

### C. Compact only state and assembly

This reduces the outermost duplication while retaining recursively expanded
support, assurance, receipt, and manifest identities.  It creates two reference
models without removing the inner scaling wall.  It is useful only as a narrow
compatibility bridge, not as the preferred production contract.

## Human rule-gate outcome

Option B was accepted as the CR-1 candidate direction, subject to ADR 0040's
release-blocking implementation evidence.  The complete-envelope vertical is
preserved as a differential oracle until the new path proves:

- exact logical-content roundtrip against the v1 closure;
- no missing, duplicate, or multiply assigned artifact;
- no lost dependency occurrence, origin, evidence role, or independent path;
- equal-address/unequal-byte collision quarantine;
- order-independent manifest identity;
- missing/corrupt artifact non-verdict behavior;
- registered profile-specific validation for JSON and non-JSON bytes;
- unchanged scoped mathematical receipts and claim projections;
- one category-algebra evaluation per unique full binding in a production
  session; and
- a fresh independent replay that does not consume the session cache as a
  second evidence path.

Only after those controls pass should the successor guarded writer, durable
proposal archive, state, assembly, and product activation be built on the new
reference contract.  No database migration, remint, or activation is
authorized by this audit or ADR 0040 acceptance.

## Immediate implementation order after the decision

1. Freeze the exact v1 A1 result and complete-envelope closure as a differential
   fixture; do not make its runtime a release threshold.
2. Specify a versioned compact record reference, profile registry, dependency
   occurrence, and closure-manifest schema.
3. Implement a process-local resolver with exact byte collision checks,
   profile-specific validation, and no scientific authority of its own.
4. Adapt one N-to-F-to-R proposal/receipt chain and prove unchanged mathematical
   receipts with one C4 parent evaluation.
5. Add state/assembly projection over resolved receipts with zero category
   algebra callbacks.
6. Add the guarded writer only after exact closure, crash ordering, and
   idempotent/equal-address collision tests pass.
7. Run independent fresh replay and representative category/symmetry verticals
   before any immutable activation review.
