# 0037 — Certificate-backed based-ring canonicalization release architecture

**Status:** accepted human release-architecture decision, 2026-07-31;
release-candidate implementation authorized, immutable rule release, migration,
writer admission, product activation, and genesis use deferred

**Decision handle:** `SYM-CAN-R1`

**Builds on:**
[ADR 0028](0028-normalized-immutable-claim-ledger-and-assembled-view.md),
[ADR 0034](0034-exact-primary-artifact-envelopes-and-validator-boundaries.md),
[ADR 0035](0035-lrat-evidence-for-scalable-based-ring-canonicalization.md),
and [ADR 0036](0036-claim-calibrated-based-ring-canonicalization-integration.md)

**Pre-decision audit:**
[2026-07-31 based-ring canonicalization release-authority audit](../reports/based-ring-canonicalization-release-authority-pre-audit-2026-07-31.md)

## Context

ADR 0035 fixes the proof-carrying LRAT evidence profile for the unchanged
`unit-duality-layout-lexmin@v1` based-ring identity. ADR 0036 separates exact N
validity, canonical-identity admission, and the stronger coordinate pullback
plus complete `Aut(N)` context. The proposal implementation and a
persisted-package rank-31 Python/Julia replay qualify those semantics, but a
proposal hash or successful development replay cannot grant admission or
product authority.

The remaining boundary must reuse the normalized claim architecture rather
than create a second scientific ledger. It must also bind the complete
multi-blob proof package, independent replayers, exact component closure, and
actual route outcome without turning missing resources or implementation
failures into mathematical verdicts.

## Decision

### D1 — Acceptance authorizes a release candidate, not a release

This ADR authorizes implementation and qualification of the exact
release-candidate architecture below. Every new schema, registry, component,
receipt, and writer path remains non-authoritative until a later human
immutable-rule decision inspects its frozen bytes and complete regression,
migration, and source-firewall evidence.

No current product entrypoint, released identity, historical record, database
row, admission manifest, or genesis rule changes merely because this ADR is
accepted.

### D2 — There is one guarded writer and one normalized claim architecture

Certificate-backed canonicalization must reuse ADR 0028's single guarded
writer, normalized immutable claim records, admission receipts, and component
bindings. It must not introduce a canonicalization-specific product writer,
mutable result table, validity ledger, or independent release authority.

The successor records for N validity, canonical-identity admission, and
equivalence context remain distinct. The based-ring subject identity remains
unchanged. Subject resolution is represented through the existing admission
and guarded-writer architecture unless a later exact schema audit proves that
a separate reusable proposition is required.

### D3 — Components are exact, scoped, and content-bound

The release candidate extends the existing validation-suite component roles
under exact canonicalization scopes. It binds:

1. evidence-package location and member reconstruction;
2. package and logical certificate parsing;
3. the composite assurance-level-3 replay;
4. N validity and canonicalization proposition validation;
5. the matching N-validity/canonical-admission subject join; and
6. the equivalence-context relation consumed by complete F or joint F/R
   quotienting.

Unsupported scopes fail closed. A component binding includes its exact
registry, dependency closure, callable, semantic contract, and scope. A
component address alone supplies no verdict.

### D4 — Evidence is a closed, portable, multi-blob package

The package manifest has canonical bytes and a content-derived identity. It
accounts exactly once for every required semantic member role while retaining
every distinct supplied artifact instance. Each member has a safe logical
name, exact byte length, SHA-256 digest, media/encoding profile, and semantic
role. Logical names are repo- and machine-independent and cannot contain
absolute paths, parent traversal, aliases, or platform-dependent separators.

The locator receives an operational package root separately from the
scientific manifest. It opens members beneath that resolved root without
following an identity-changing path, streams their length and digest checks,
and rejects missing, extra-required, duplicate-role, duplicate-name,
wrong-size, wrong-digest, unsafe-path, and file-replacement cases. A manifest
hash is an address, never a proof result. Large members need not be copied or
materialized in memory merely to validate the package.

### D5 — Replay once at admission; reuse only under identical bindings

Every independent replay required by the selected assurance profile runs at
admission and retains its individual typed result. Downstream consumers may
reuse the admitted record only when the complete logical input, ruleset,
package, component registry, component closure, assurance profile, and route
bindings are identical.

This is exact memoization of an admitted proposition. It is not trust in a
solver return, proof digest, expected answer, cache hit, or earlier process.
Any binding change requires fresh replay.

### D6 — Route eligibility and failures are typed

`required_route` has no fallback. A route-agnostic request may try only methods
released for its exact scope and records every attempt plus the actual
successful method. Differential mode requires every named method to complete
and agree on all common normalized fields. Telemetry may order eligible
methods but has no theorem meaning.

Only a completed evidence validator may return a typed
`EVIDENCE_REJECTED` result for malformed, stale, mismatched, or
mathematically invalid evidence. Capability absence, missing resources,
interruption, resource exhaustion, implementation failure, and unclassified
exceptions remain typed `UNRESOLVED` non-verdicts. Catch-all conversion of an
implementation exception into evidence rejection is forbidden.

### D7 — Scientific scope is never selected by resources

Rank, level, coefficient size, proof size, time, memory, current machine
capacity, and observed route performance do not narrow the relabeling domain,
canonical proposition, minimizer-completeness proposition, automorphism
action, or required replay. Resource observations may expose algorithmic
problems and guide scheduling; they never become scientific thresholds.

The architecture may avoid scientifically redundant work, including a second
factorial automorphism search, repeated downstream replay of one immutable
proof, and repeated physical copies of identical evidence. It may not trade
correctness, accuracy, completeness, or rigor for those savings.

### D8 — Migration is item-accounted and genesis remains source-blind

Historical combined N records remain preserved and compatibility-only until
every occurrence receives an explicit migration disposition. A successor link
or matching hash does not admit a current claim. The final database is
generated cleanly through the released successor path; historical records and
the three external databases remain validation inputs and cannot cause, patch,
schedule, or deduplicate source-blind genesis output.

Based-ring admission grants no F, R, pivotal, balanced, ribbon, modular,
compatible-unitary, categorifiability, novelty, realization, or census
conclusion. Distinct F/R categories over the same based ring remain distinct.

## Required evidence before immutable rule release

After the implementation bytes are frozen, a separate human release decision
requires all of the following:

1. fresh integrated rank-31 Python and independent Julia reconstruction from
   only the persisted closed package;
2. exact agreement with the unchanged canonical payload and the independently
   qualified assurance-level-3 LRAT result, including the reference replay;
3. adversarial package/locator controls for path, size, digest, closure,
   duplicate role/name, collision, replacement, missing, and unexpected
   members;
4. exact successor identity, claim-contract, validation-suite, component, and
   unsupported-scope controls;
5. typed evidence rejection versus implementation, capability, and resource
   non-verdict controls;
6. the complete 115-ring exhaustive/certificate differential and affected F/R
   equivalence-context differentials;
7. guarded-writer, admission, migration, source-firewall, privacy, and complete
   affected regressions; and
8. inspection of the exact frozen schemas, registries, dependency closure,
   component bindings, migration universe, and activation diff.

Until all eight gates close and that later decision is accepted, every new
artifact remains a release candidate with no writer or product authority.

## Science-first and efficiency audit

The decision preserves the complete relabeling and automorphism domains,
separates every claim at the layer where it is meaningful, blocks
implementation failures from becoming mathematical negatives, and forbids
transitive categorical authority. It therefore satisfies correctness,
accuracy, completeness, and rigor before performance.

Its efficiency effects remove only scientifically redundant work: duplicate
factorial searches, repeated immutable proof replay by identical downstream
consumers, and duplicate multi-gigabyte physical copies. Streaming package
verification and exact memoization do not weaken any proposition or evidence
obligation. The explicit complete `Aut(N)` action and composite independent
replay remain required costs wherever the selected scientific claim consumes
them.

## Post-acceptance implementation boundary

The closed package, typed composite replay, separated successor identities,
and scoped component overlay are now implemented at release-candidate scope.
The subsequent
[guarded-admission gap audit](../reports/based-ring-canonicalization-guarded-admission-gap-audit-2026-07-31.md)
mechanically confirmed that the existing claim runtime is digest-bound to the
root subject/artifact contract and cannot consume those successors through a
callback. A v12 subject/artifact successor and an exact root-plus-v2--v12
effective-contract compiler now close the non-authoritative contract side.
Changing the generic claim runtime remains a separate human architecture
decision; no successor claim, admission, writer action, or product row has
been minted.
