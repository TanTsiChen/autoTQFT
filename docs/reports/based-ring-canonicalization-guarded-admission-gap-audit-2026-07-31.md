# Based-ring canonicalization guarded-admission gap audit — 2026-07-31

## Scope

This is the post-implementation boundary audit required by
[ADR 0037](../decisions/0037-certificate-backed-based-ring-canonicalization-release-architecture.md).
It asks whether the new closed-package, assurance-level-3 replay, separated
N-validity/canonicalization/context identities, and scoped component bindings
can already enter the existing claim/admission/guarded-writer path without
changing their scientific meaning.

The answer is **no**.  The release-candidate evidence path is internally
replayable, but the current claim runtime is intentionally bound to an older
immutable registry closure.  This is a release blocker, not a reason to weaken
or collapse any claim.

## Mechanical findings

1. `prototype/atlas_claim_contract_registry.py` binds, by exact semantic
   digest, the root `atlas-subject-artifact-registry@v1` proposal and the
   existing Atlas identity successor.  Its schema also requires that exact
   root subject/artifact registry shape.
2. `prototype/atlas_claim_record.py` loads those registries at module import
   and constructs immutable artifact, subject, policy, and identity-profile
   projections from them.  Runtime callbacks validate concrete instances;
   they cannot replace the bound vocabulary or its identity domains.
3. `prototype/atlas_claim_state.py` and `prototype/atlas_assembly.py` inherit
   the same claim-contract closure.  The current guarded writer is one
   nonmutating proposal writer over fully assembled claim history; it is not a
   generic escape hatch for unadmitted support records.
4. The artifact successors `v2` through `v11` and the component successors
   explicitly retain `successor_claim_runtime_adapter_contract` as an open
   requirement.  Their exact validators are executable, but the current claim
   runtime does not consume their replacement bindings.
5. The ADR 0037 release candidate adds identity-registry `v8` and component
   registry `v12`.  In particular, N-validity-v2 deliberately excludes both a
   semantic subject and a canonicalization premise, while the canonicalization
   proposition and complete `Aut(N)` context have separate identities.  None
   of these profiles occurs in the current claim-contract closure.
6. The historical N artifact/profile remains compatibility-only.  It cannot
   be reinterpreted as N-validity-v2 or as a canonicalization admission, even
   when the underlying coordinates happen to match.

These facts are checkable from immutable registry bindings and module-level
runtime projections; they do not depend on an expected category answer or an
external database.

## Forbidden shortcuts

The following would violate the accepted scientific boundary:

- presenting N-validity-v2, the canonicalization proposition, or the context
  under the legacy `complete-n-primary-artifact-body@v1` identity;
- treating a proposal subject-resolution receipt as an admitted claim;
- letting a callback silently replace the claim runtime's bound registry;
- sending the new support identities directly to the existing writer without
  assurance, claim, admission, state, and assembly validation;
- creating a canonicalization-specific product writer or mutable result
  ledger; or
- rewriting historical records in place instead of assigning every legacy
  occurrence an item-accounted disposition.

The canonicalization package is support for resolving one exact based-ring
subject and for later F/R quotient semantics.  It is not, by itself, a
categorification, a category row, or a product-uniqueness result.

## Required implementation order

1. **Subject/artifact successor.** Add one content-bound successor overlay for
   the N-validity-v2, canonicalization-proposition, unchanged based-ring
   subject join, and separate equivalence-context relation.  It remains a
   release candidate and must keep the context out of the N-only subject join.
2. **Effective contract compiler.** Materialize the exact root-plus-successor
   subject/artifact semantics from a content-bound registry closure.  Duplicate
   ids, missing bases, digest drift, ambiguous replacements, and unknown
   profiles must fail closed.  Compilation changes no historical registry.
3. **Successor claim-runtime architecture decision.** Before altering claim
   admission, decide a generic policy for consuming a frozen runtime contract.
   The recommended design is one parameterized claim engine with two exact
   adapters: a byte-compatible legacy adapter and a successor adapter bound to
   the new identity, subject/artifact, component, and claim-contract closure.
   The adapter must not be canonicalization-specific and must not mint product
   authority.
4. **Assurance and claim validation.** Bind the closed package, individual
   E3 replay results, exact components, N-validity, canonical proposition, and
   subject join into the successor assurance/claim records.  Only completed
   typed evidence rejection may reject evidence; all implementation,
   capability, interruption, and resource failures remain non-verdicts.
5. **Admission, state, and assembly.** Reuse the existing normalized admission
   receipt, state fold, conflict, release-scope, and assembly semantics under
   the exact successor runtime closure.
6. **Single guarded writer.** Only a completely assembled category/spine view
   may reach the one guarded writer.  No support-layer record obtains a second
   writer or transitive category authority.
7. **Qualification and release.** Run a full legacy-compatibility differential,
   one complete A1 category vertical differential, the frozen rank-31 replay,
   the complete 115-ring and affected F/R context differentials, migration and
   source-firewall controls, then require the separate human immutable-rule
   release decision from ADR 0037.

## Science-first audit

- **Correctness:** the new propositions cannot be admitted under a contract
  that does not name them; the subject requires matching positive N validity
  and canonicalization, not either one alone.
- **Accuracy:** N validity, canonical identity, based-ring subject, and the
  stronger equivalence context retain different exact identities and consumer
  scopes.
- **Completeness:** every successor registry, component, evidence member,
  replay result, and legacy occurrence must be accounted; no resource result
  removes a mathematical case.
- **Rigor:** registry digests, content closures, typed component results,
  admission receipts, and the single guarded writer form an explicit chain of
  authority.  A callback, solver return, matching expected answer, or proposal
  receipt cannot substitute for that chain.

## Efficiency implications without scientific weakening

The frozen effective runtime contract should be compiled and schema-validated
once per process, then reused as immutable metadata while every scientific
instance is freshly validated.  The complete E3 package is replayed once at
admission and may be reused only under identical input and component bindings.
These remove redundant registry work and duplicate proof replay; they do not
remove a relabeling, proof member, independent checker, claim, or migration
item.  No rank, level, time, memory, proof-size, or machine-capacity threshold
is introduced.

## Decision boundary

The subject/artifact successor and fail-closed effective-contract compiler are
direct consequences of ADR 0037. The broader runtime rule subsequently
received the required human decision as
[ADR 0038](../decisions/0038-versioned-successor-claim-runtime-and-admitted-support-records.md).
The second candidate milestone now binds an explicit RuntimeContract to both
typed support and successor assurance/admission implementations. A shared
version-neutral engine constructs the exact dependency/admission graph, the
legacy claim-state adapter retains byte-exact dependency-edge behavior, and a
native Fibonacci subject-plus-context manifest closes the successor support
dependencies under fresh component-bound E3 replay. This is candidate
admission only. It does not yet implement or authorize successor state,
common assembly, A1 N/F/R successor claims, the guarded-writer path,
migration, immutable release, or product activation.
The alternatives and accepted exact policy are recorded in the
[successor claim-runtime architecture audit](successor-claim-runtime-architecture-pre-audit-2026-07-31.md).
