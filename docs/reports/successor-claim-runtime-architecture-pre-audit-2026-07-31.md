# Successor claim-runtime architecture pre-audit — 2026-07-31

## Decision status

`SYM-CLAIM-A1` was accepted by the human reviewer on 2026-07-31 and is
recorded as
[ADR 0038](../decisions/0038-versioned-successor-claim-runtime-and-admitted-support-records.md).
The decision determines how the normalized Atlas record/admission engine
consumes content-bound successor contracts without changing historical record
meaning, duplicating proof work, or creating a second writer. This decision is
not an immutable-rule release or product-activation decision.

The recommended policy is one explicit, parameterized record engine with a
byte-compatible legacy adapter and a separately bound successor adapter, plus
two typed reusable support-record classes admitted through the same state,
assembly, and guarded-writer architecture as scientific claims.

## Mechanical gap established by the current code

The
[guarded-admission gap audit](based-ring-canonicalization-guarded-admission-gap-audit-2026-07-31.md)
already establishes that the legacy runtime binds the root registry closure at
module import. Further inspection establishes two additional schema facts:

1. `atlas_claim_record.py` assurance-v1 accepts exactly one logical evidence
   reference. A closed multi-blob package can satisfy that cardinality, so the
   five package members do not require five artificial top-level evidence
   records.
2. Its replay callback must return one fixed verdict containing only locator,
   parser, replayer, asserted outcome, and the claim replay target. The stored
   replay-result identity wraps that fixed verdict. It cannot retain the ADR
   0037 E3 component binding/result, N-validity-v2 proposition,
   canonicalization proposition, or subject-resolution result.
3. A claim key validates its subject before a claim assertion, assurance
   bundle, or admission receipt exists. Supplying a subject-resolution result
   only through an in-memory callback would therefore let an unrecorded object
   establish the claim address; the later record would not be a closed proof
   of how that subject was resolved.
4. Replacing the logical N artifact identity with a combined support envelope
   would undo the accepted separation of physical N, logical N, N validity,
   canonicalization, subject identity, and equivalence context.
5. Attaching the support to an arbitrary predicate claim such as `rank` would
   make based-ring existence depend on whichever claim happened to be emitted
   first. Repeating the complete support in every claim would also defeat
   exact replay reuse and create multiple possible provenance histories for
   the same subject.

Consequently, registry parameterization alone is insufficient. The successor
runtime needs a persistent, reusable support layer inside the same normalized
admission graph.

## Candidate policies considered

### A. One parameterized engine with typed support records — recommended

Extract the record, dependency, admission, state, conflict, assembly, and
writer algorithms behind one immutable `RuntimeContract`. Keep two exact
adapters:

- the legacy adapter binds the current registries and schemas and must
  reproduce every existing identity and canonical byte exactly;
- the successor adapter binds the new claim contract, identity v8, compiled
  subject/artifact v12 contract, scoped component registry, and successor
  record schemas.

Add two generic support record types:

- a **subject-resolution record** binds one exact subject to its complete
  primary artifact, required validity/canonicalization propositions, evidence
  replay results, and exact component bindings;
- an **additional-artifact relation record** binds an artifact such as the
  complete based-ring equivalence context to its exact subject, support
  propositions, component result, and allowed consumer scopes.

Both are admitted by the same normalized admission/state architecture and are
dependencies of later claim records. They are not Atlas proposition claims,
category identities, or product rows by themselves. The one assembly path and
one guarded writer account for claims and their complete admitted support
closure together.

This closes the subject-before-claim cycle without selecting an arbitrary
predicate claim and permits exact replay reuse under identical bindings.

### B. Copy the claim/state/assembly modules for v2 — rejected

A copied successor stack would initially be easy to wire, but every conflict,
state, dependency, collision, or writer fix would then need two independent
implementations. Divergence could change scientific behavior by record
version. This is not an acceptable long-term correctness boundary.

### C. Keep support outside the normalized ledger — rejected

An external subject cache or callback could return the unchanged based-ring
identity to the legacy claim runtime. The stored claim would not bind the
exact propositions, evidence result, or components that established the
subject, so fresh replay and migration could not reconstruct its authority.

### D. Reinterpret legacy artifacts or mutate module globals — rejected

Compatibility records do not have successor meaning. Import-order mutation or
monkey-patching would make record validity depend on process state rather than
content-bound contracts and would invalidate the existing identity closure.

### E. Add a canonicalization-specific ledger or writer — rejected

This would create competing authority and violate ADR 0028 and ADR 0037. The
new support types belong to the one generic dependency/admission graph.

## Recommended `SYM-CLAIM-A1` policy

1. **One engine, explicit contract.** Every record operation is bound to one
   immutable `RuntimeContract`; successor fallback, ambient module mutation,
   and registry auto-upgrade are forbidden.
2. **Exact legacy façade.** Existing public legacy functions remain as a thin
   adapter over the engine. All current fixtures must reproduce identical
   identities, documents, conflicts, folds, assemblies, and writer proposals.
3. **Versioned successor façade.** Successor records bind a new claim-contract
   digest and schemas. A successor adapter never accepts a legacy record as a
   current record; migration is item-accounted and explicit.
4. **Typed reusable support.** Subject resolution and additional-artifact
   relations are distinct admitted support records. They retain exact
   proposition identities, package/evidence replay identities, component
   bindings, outcomes, and dependency edges.
5. **No arbitrary anchor claim.** A based-ring support record is admitted on
   its own exact semantics, not through `rank`, commutativity, or another
   conveniently available Atlas proposition.
6. **Closed claim support.** A successor claim references the admitted subject
   support and every required artifact-relation support. The admission
   validator replays their exact closure before issuing a receipt.
7. **Scoped context.** N-only subject resolution never consumes the stronger
   pullback/full-`Aut(N)` context. Scalar F and joint F/R equivalence consumers
   require the matching admitted context relation. Other consumers cannot
   acquire it transitively.
8. **Complete E3 retention.** The assurance successor retains the composite E3
   result and every individual checker result under the exact package,
   component, runtime, and proposition bindings. It may be reused only for an
   identical closure.
9. **Typed non-verdicts.** Evidence rejection, scientific disagreement,
   unsupported scope, capability failure, resource failure, interruption, and
   implementation failure remain distinct. Only completed validator rejection
   may reject evidence; operational failure never refutes a category.
10. **One state/assembly/writer path.** Support and claim records share
    dependency closure, collision controls, state folds, release-scope
    accounting, and the single guarded writer. No support record alone grants
    product authority.
11. **No scientific resource threshold.** Runtime compilation and replay
    scheduling introduce no rank, level, proof-size, time, memory, or machine
    eligibility rule.
12. **Release remains separate.** This policy authorizes only a
    release-candidate implementation. Migration, frozen rank-31 replay,
    complete affected differentials, source-blind genesis, writer activation,
    and immutable rule release remain later gates.

## Science-first audit

- **Correctness:** every subject used by a claim has a persistent admitted
  derivation; context cannot leak into or be omitted from the wrong consumer;
  historical bytes retain their original meaning.
- **Accuracy:** package, logical N, validity, canonicalization, subject,
  context, component, claim, and admission identities remain distinct and are
  joined only by explicit typed records.
- **Completeness:** admission and assembly account for the complete support
  dependency graph; no source, proof member, component result, legacy item, or
  failure branch disappears.
- **Rigor:** the one content-bound engine and one writer replace ambient
  callbacks as authority. A solver return, cache, expected answer, external
  database, or arbitrary anchor claim cannot establish a subject.

## Search and validation efficiency audit

This design does not add a second mathematical replay. Static registry/schema
semantics are compiled once per process while their source bytes are reread and
rehash-checked; each scientific record and dependency remains freshly
validated. One admitted E3 result is reused only under identical bindings,
rather than reread for every downstream predicate. The small support-record
graph is metadata and exact identities, not a copy of the multi-gigabyte proof
package. These choices remove redundant work without trading time for space or
weakening a proposition.

## Required implementation gates if accepted

1. freeze the `RuntimeContract` and successor claim-contract schemas;
2. extract the engine while retaining a byte-exact legacy façade;
3. implement subject-resolution and artifact-relation records plus mutation
   controls;
4. implement successor assurance, admission, state, and dependency closure;
5. pass every existing claim/state/assembly byte differential;
6. pass one complete A1 N/F/R vertical successor-record differential;
7. connect only the common assembly output to the existing single guarded
   writer proposal;
8. perform the frozen rank-31, 115-ring, affected F/R, migration,
   source-firewall, privacy, and reference gates; and
9. return for the separate immutable-rule release decision.

## Implementation status after candidate milestone 2

Gates 1--4 are now partially closed at candidate scope: the explicit runtime,
support, assurance, and admission schemas are content-bound; the generic
dependency/admission graph engine is extracted; the legacy dependency graph
has a byte-exact reference differential; typed subject-resolution and
artifact-relation records enter one closed successor admission manifest; and a
native Fibonacci E3 vertical plus adversarial controls passes. This does not
claim that the successor predicate-claim contract, state fold, or assembly is
implemented. Consequently gate 5 is not yet the complete legacy
claim/state/assembly differential, and gates 6--9 remain open. No candidate
receipt or manifest has released admission, writer, migration, or product
authority.
