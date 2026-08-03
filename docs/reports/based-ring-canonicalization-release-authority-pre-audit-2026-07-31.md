# Based-ring canonicalization release-authority pre-audit — 2026-07-31

## Status and scope

This is the pre-decision audit for `SYM-CAN-R1`. The human
release-architecture decision was accepted on 2026-07-31 and is recorded by
[ADR 0037](../decisions/0037-certificate-backed-based-ring-canonicalization-release-architecture.md).
That acceptance authorizes only the scoped proposal/release-candidate
implementation described below; it is not the later immutable-rule release.
This document does not release a validator component, evidence profile,
identity registry, admission, writer, migration, product entrypoint, or
database row.

The authorized package/identity/component implementation and the subsequent
subject/artifact successor are now present as release candidates. The
[post-implementation guarded-admission audit](based-ring-canonicalization-guarded-admission-gap-audit-2026-07-31.md)
found that the legacy claim runtime cannot consume their registry vocabulary;
the generic successor runtime decision and admission path therefore remain
open without weakening or reinterpreting any record.

It assumes the scientific and algorithm-integration decisions already accepted
in [ADR 0035](../decisions/0035-lrat-evidence-for-scalable-based-ring-canonicalization.md)
and [ADR 0036](../decisions/0036-claim-calibrated-based-ring-canonicalization-integration.md).

The question is narrow: how can the qualified exact canonicalization result
acquire reusable authority without weakening the existing claim, evidence,
subject, and writer boundaries?

## Existing authority that must be reused

[ADR 0028](../decisions/0028-normalized-immutable-claim-ledger-and-assembled-view.md)
already requires one guarded writer and a closed release manifest.  Solvers,
constructors, external adapters, and agents emit proposals or evidence; none
may mint an admitted claim or product object directly.  The existing claim
runtime also separates exact evidence-replay results, accounted assurance
bundles, validation-suite component bindings, admission receipts, dependency
closure, and assembled product revisions.

Therefore based-ring canonicalization must not introduce a second writer, a
private claim ledger, or a special path that bypasses the guarded writer.  It
needs scoped implementations of existing validation-suite responsibilities:

- artifact location and complete evidence-package closure;
- exact parsing and reconstruction;
- composite independent evidence replay;
- N-validity and canonicalization proposition validation;
- exact subject resolution; and
- the additional relation from a canonicalization admission to the stronger
  equivalence context consumed by F/R quotients.

No new global validation-suite role is presently justified.  A successor
component overlay may implement new scopes for the existing roles while every
unimplemented scope continues to fail closed.

The latest component-registry successor still leaves `artifact_locator`,
`evidence_replayer`, `assurance_bundle_validator`, and the claim-runtime roles
open.  The historical pre-ledger `prototype/store.py` handles small canonical
JSON objects but does not implement multi-blob package closure, streaming
member verification, release-manifest accounting, or collision quarantine.
Several scoped path validators reject traversal for their own artifacts, but
none is a released general locator.  Reusing the validation-suite role while
adding a canonicalization-specific scope is therefore necessary; reusing the
pre-ledger store as scientific authority would not be sufficient.

## Gaps found in the proposal implementation

### 1. Structural validation is not replay authority

The ADR 0036 proposal records are content-addressed and internally checked, but
their constructors and envelope validators are deliberately not released
components.  A self-consistently reminted proposal document is not evidence
that Python, Julia, or the reference checker freshly replayed the bound proof.
No product consumer may infer authority from a proposal schema, digest, or
Boolean replay field.

The released admission must instead bind the exact logical N presentation,
canonical payload, complete minimizer set, evidence package, route profile,
validator components, component dependency closure, and the complete fresh
replay verdicts.  A changed released component or dependency closure produces
a new admission; it cannot silently inherit an old result.

### 2. The current N proposition is intentionally the wrong release boundary

The existing proposal N-validity proposition also constructs the canonical
based-ring subject through the factorial legacy route.  ADR 0036 does not
reinterpret that record.  A successor N-validity record must prove only the
complete N axioms and contain neither a semantic subject nor a
canonicalization premise.

The historical combined record remains compatibility-only pending an
item-accounted disposition.  It is not rewritten into the successor record.
Clean product generation must create the successor admissions from the exact
source-blind logical data and released components.

### 3. The large proof is a multi-blob evidence package

The selected level-30 evidence contains a certificate manifest, two CNFs, and
two LRAT proofs, including one proof larger than 17 GB.  A single detached
certificate hash does not account for that closure, while embedding all bytes
in JSON or materializing the package in memory is unnecessary and harmful.

The released artifact profile should use one canonical package manifest whose
members have safe relative logical names, exact sizes, digests, encodings, and
roles.  The release manifest accounts the package manifest and every member.
The locator resolves members from a content-addressed store, verifies exact
bytes by streaming, rejects path escape and same-address unequal bytes, and
passes no absolute machine path into scientific identity.

The proposal-v2 certificate already carries most of this logical member
manifest.  The release review should reuse it or define a minimal successor,
not add a second redundant package description whose fields could disagree.
The missing boundary is released locator/closure accounting, not another copy
of the proof metadata.

This is a physical representation rule, not a time or memory cutoff.  Every
logical proof byte remains retained and replayable.  Multiple physical copies
with identical exact bytes may share storage without becoming distinct
scientific evidence.

### 4. E3 replay belongs at admission, not every consumer

The selected assurance profile requires independent Python and Julia
reconstruction/replay plus the source-pinned Lrat-Trim development reference.
The composite evidence component must retain the separate result of each path
and reject any disagreement.  Solver output and the reference checker alone
remain non-authoritative.

The complete package is replayed at the canonicalization admission gate.  The
resulting component-bound immutable admission may then be reused by subject,
F/R, and refinement consumers under exact identity and component bindings.
Those consumers must not each reread the multi-gigabyte proof.  Reuse is exact
admission memoization, not trust in a proposer or digest.

### 5. Based-ring identity and equivalence context remain different records

A positive matching N-validity admission and canonical-identity admission
resolve the unchanged `based-ring-canonical-key@v1` subject.  Evidence,
component, route, and pullback identities do not enter that mathematical
subject.

The versioned legacy pullback and complete canonical `Aut(N)` action form a
separate exact artifact.  Every released scalar-F, joint-F/R, or refinement
component whose quotient uses that action must require the matching context.
An N-only consumer must not require it.  Cardinality alone, a solver-selected
primary, or a partial generator list cannot replace the currently selected
complete explicit action.

### 6. Evidence rejection needs a typed implementation boundary

The proposal route executor currently classifies every caught `ValueError` as
`EVIDENCE_REJECTED`.  The proposal has no verdict or product authority, so this
does not refute an N presentation or category.  It is nevertheless too broad
for a released component: an unanticipated implementation defect can also
raise `ValueError` and must remain `UNRESOLVED`, not be attributed to bad
evidence.

The released route must use typed component results or a typed exception
boundary.  Only a completed validator result that identifies a malformed,
stale, mismatched, or mathematically invalid evidence package may reject that
evidence.  Missing capability, resource failure, an unclassified exception,
and implementation failure remain operational non-verdicts.  A catch-all
exception-to-rejection conversion is forbidden.

## Recommended `SYM-CAN-R1` release-architecture policy

The following policy is recommended for a human architecture decision.  Even
if accepted, every resulting implementation remains non-authoritative until
the separate final release decision required below:

1. **One writer:** reuse the single guarded writer and existing normalized
   claim/admission architecture; do not create a canonicalization-specific
   writer or product ledger.
2. **Successor identities:** register the necessary separate successor
   identities for N-validity, canonical-identity admission, and equivalence
   context.  Keep the based-ring subject profile unchanged.  Record subject
   resolution through the existing guarded-writer/admission event unless a
   later schema audit proves that a distinct reusable proposition is required;
   the proposal-only subject-resolution receipt is not automatically a release
   schema.
3. **Scoped component overlay:** bind package location, parser, composite E3
   replay, proposition validation, subject join, and context-to-F/R relation
   through existing validation-suite roles under new exact scopes.
4. **Closed evidence package:** use a canonical multi-blob manifest with
   content-addressed streaming member verification and complete release-manifest
   accounting.  A manifest hash is an address, not a proof verdict.
5. **Replay once, reuse exactly:** run every required independent replay at
   admission and retain the individual verdicts.  Downstream consumers reuse
   the admitted record only under identical component and input bindings.
6. **Route eligibility is explicit:** `required_route` cannot fall back;
   route-agnostic execution may try only methods released for that exact scope
   and records all attempts; differential mode requires all named methods to
   complete and agree.  Telemetry may order routes but has no theorem meaning.
7. **Typed failures:** only an explicit completed evidence-validator rejection
   may be recorded as evidence rejection; implementation, capability, resource,
   and unclassified failures remain `UNRESOLVED` non-verdicts.
8. **No scientific thresholds:** rank, level, coefficient, proof size, time,
   memory, or current machine capacity never narrows the proposition.  Resource
   outcomes remain non-verdicts.
9. **No premature migration:** historical combined N records remain preserved
   and compatibility-only until an item-accounted disposition.  The final
   source-blind database is generated cleanly through the successor path;
   external and historical records remain validation inputs, not causes.
10. **No transitive categorical authority:** based-ring admission grants no F,
   R, pivotal, balanced, ribbon, modular, compatible-unitary,
   categorifiability, novelty, or census conclusion.

## Science-first audit of the recommendation

- **Correctness:** the subject cannot be resolved from canonicalization alone;
  all route and component disagreements block admission; downstream quotients
  cannot omit their exact group action; and an implementation exception cannot
  be relabelled as rejected mathematical evidence.
- **Accuracy:** complete logical coordinates, duality, payload, minimizers,
  proof-package closure, actual route, individual replayers, component bytes,
  pullback, and every automorphism remain bound at the layer where each is
  meaningful.
- **Completeness:** no relabeling or automorphism is dropped, no resource
  outcome becomes a negative claim, and every package member and migration
  occurrence is accounted.
- **Rigor:** authority comes only from fresh component-bound replay and the one
  guarded writer; proposal hashes, solver output, finite regressions, and
  expected external answers cannot substitute for proof.

## Search and validation efficiency audit

The recommendation removes no proof obligation.  It avoids three scientifically
redundant costs: a second factorial automorphism search, repeated replay of one
immutable multi-gigabyte proof in every consumer, and repeated physical copies
of identical evidence bytes.  Streaming member verification avoids full-package
materialization without trading time for a weaker claim.  The explicit
`O(|Aut(N)|)` action and composite E3 replay remain real costs because the
current scientific contract requires them.

No performance model chooses truth, omits a candidate, narrows the logical
relabeling domain, or changes identity.  Future compact complete group or proof
representations require their own independently replayed successor profile.

## Pre-implementation large-witness qualification

The current proposal implementation has now passed the intended pre-decision
rank-31 integration check from only the persisted A1 level-30 certificate and
its four bound CNF/LRAT members.  The Python process forbade PySAT imports,
removed native producer/checker paths, independently replayed complete N
validity, reconstructed and replayed both LRAT propositions, then built the
canonical admission, the complete equivalence context, and the unchanged
based-ring subject.  Its exact proposal identities were:

- logical presentation
  `LP2-sha256-3e21a4cc66750080e000fb7a7a9fa905363bb1289ba8dbccbe1f5ff55f3fc05d`;
- route result
  `CR2-sha256-ebfef1adf8678b380674e7d78ffd3c1678acfd234e69bcb42f0157d2329963cd`;
- canonical admission
  `CA2-sha256-8b1104a60ea37dc490fba88333b8af72648b0a56e61fb4e407b77849e8679f8f`;
- equivalence context
  `EC2-sha256-c6b4b5ce13dd750fc5ea24991c625e81fb27254101683466aa8f9607cf674316`;
  and
- unchanged lower based-ring subject
  `BR2-sha256-38b96a7e2cec37660f4b53fe5b1244072043d0600dbf8bda9a6906410943deb9`.

The lower subject consumed no equivalence context.  A current independent
Julia process separately reconstructed the certificate, both challenges and
both proof databases.  A mechanical field comparison found exact agreement on
canonical-payload SHA-256
`e54a570004ecd9d89be40666c4eca443c963c804a45e917c6767d5fe721c3efe`,
automorphism order two, the legacy primary, and every entry of both canonical
label-image permutations.  The already qualified source-pinned Lrat-Trim
result remains the third development replay for these unchanged proof bytes;
neither Python nor Julia result claims level-3 authority alone.

Python reported 1,918,786 milliseconds inside the integration call,
892,321,792 bytes maximum RSS, and zero swaps.  Julia reported 2,896.98 seconds
of user CPU, 2,245,885,952 bytes maximum RSS, and zero swaps.  Its wall clock
included a host sleep and is excluded from computation timing.  All resource
figures are diagnostic observations, not scientific budgets or eligibility
rules.

This qualification establishes that the proposed layer composition works on
the selected large witness.  It does not bind the not-yet-implemented package
locator, component registry, assurance result, admission writer, or release
manifest.  Gates that require those exact final bytes must be replayed after
the candidate implementation is frozen.

## Required evidence before the later immutable-rule release decision

1. fresh integrated level-30 Python and Julia replay from only the persisted
   package, reconstructing the canonical admission and equivalence context
   (**pre-implementation qualification passed; repeat under the frozen final
   candidate component closure**);
2. exact agreement with the existing canonical payload and the independently
   qualified level-30 E3 record (**pre-implementation qualification passed;
   final assurance binding remains open**);
3. a proposal package-manifest/streaming-locator vertical slice with path,
   size, digest, missing-member, duplicate-role, and collision controls
   (**release-candidate slice passed; immutable release remains open**);
4. candidate successor registry and component bindings with unsupported scopes
   failing closed, including typed evidence rejection versus implementation
   failure (**identity/component and subject/effective-contract candidates
   passed; successor claim-runtime binding remains open**);
5. full 115-ring exhaustive/certificate differentials and downstream F/R
   context differentials (**proposal differential passed; repeat the affected
   released-component path after its bytes are frozen**);
6. guarded-writer, claim-runtime, migration, source-firewall, privacy, and
   complete affected regressions; and
7. a separate human immutable-rule decision after inspecting the exact schemas,
   registry bytes, component closure, and migration universe; acceptance of
   `SYM-CAN-R1` does not satisfy this gate.

Until all seven gates close, the proposal implementation remains useful for
experimentation and differential qualification but has no admission, writer,
or product authority.
