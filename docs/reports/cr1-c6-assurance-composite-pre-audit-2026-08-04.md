# CR-1 receipt-backed C6 assurance-composite pre-audit — 2026-08-04

## Scope and non-claims

The next artifact records exact agreement between the already validated
receipt-backed primary claim path and the already executed independent C6
mathematical path.  It is an evidence-composition step, not another category
solver or verifier run.

The composite establishes only that one exact primary-only `F` or `R` claim
and one exact independent C6 wrapper concern the same presentation, primary
receipt, logical coordinates, proposition, runtime lineage, and parent chain,
and that both outcomes are `PROVED`.  It does not establish category novelty,
family exhaustion, a global quotient, a census, released category identity,
admission, current-view membership, writer authority, or product authority.

Compatibility-only Atlas N/context envelopes remain admissible evidence for
checking the existing primary claim, but this composite must report that
native compact N/context admission evidence is absent.  A later admission
version must add that native evidence; it may not reinterpret this assurance
artifact as having supplied it.

## Native validation closures and one composite closure

Assurance construction consumes two freshly resolved native closures: the
receipt-backed `R` claim (and its exact `F` parent) is validated under the
unchanged 37-profile compact registry, while the matching C6 `R` wrapper (and
its exact `F` parent) is validated under the unchanged 47-profile registry.
The implementation must not pretend that a larger descendant registry is the
original validator capability.  It then compares every shared reference and
canonical byte across those closures.  A collision, missing byte, profile
mismatch, or unequal shared artifact fails before assurance construction and
emits no scientific verdict.

After construction, exact-address/equal-byte union of both native assignment
sets, the source-bound assurance RuntimeContract, and the two assurance
documents produces one 49-profile composite closure rooted at the `R`
assurance.  This closure is evidence composition only; it does not replace
either native validation transaction.

One process-local assurance session then:

1. requires both the fixed RuntimeContract-v3 resolved validator and a
   nonserializable capability issued only after loading the fixed,
   source-bound RuntimeContract-v5 candidate;
2. fully validates the `F` and `R` claim/support/C7 chain against the native
   37-profile closure;
3. fully validates the `F` and `R` C6 wrappers against the native 47-profile
   closure without rerunning C4 or C5;
4. compares all cross-lane joins; and
5. mints `F`, then `R`, assurance documents, with the `R` document depending
   on the exact `F` assurance.

The Runtime-v3 validator may replay the already selected one-presentation C7
identity computation while validating the primary claim.  It must not invoke
C4/C5, solve unknown coordinates, enumerate a solution family, or compute a
global quotient.  Process-local caching may avoid repeating an identical C7
validation within the same immutable primary closure, but it is never
independent evidence and may not cross closure instances.

## Mandatory exact joins

For each level, the composite binds and compares:

- the primary claim, support-v3 record, direct C7 result, compact semantic
  subject, and presentation-evidence adapter;
- the C6 wrapper, embedded independent receipt identity, independent kernel,
  distinct implementation, complete logical-coordinate references, and
  source-bound C6 profile RuntimeContract;
- the adapter's exact primary receipt and implementation against the wrapper's
  primary-evidence row;
- the claim/support/C7 adapter against the wrapper's same-level adapter;
- the claim proposition and proved value against the independent receipt's
  proposition profile and proved outcome;
- RuntimeContract-v3 against the exact base-successor runtime named by the C6
  profile RuntimeContract; and
- for `R`, the exact `F` claim/support/C7 parent and exact `F` C6 wrapper
  against the single `F` assurance parent.

Equality means identical content address, reference metadata, and canonical
bytes where the artifact is resolved.  Equality of a hash string alone is not
an accepted join.

## Construction versus replay

Construction performs the complete resolved primary-claim validation once and
records that fact in a content-addressed, source-bound composite.  Fresh
closure replay validates every exact artifact, dependency occurrence, wrapper
join, and assurance field, but does not rerun C4/C5 or recompute C7.  This is
the same evidence-DAG rule used for primary and independent receipts: an
assurance fold consumes immutable execution evidence rather than executing the
proved predicate again.

This split does not permit arbitrary document minting to gain authority.  The
assurance profile and constructor/validator sources are selected by a new
component and RuntimeContract overlay, all unsupported profiles fail closed,
and the resulting artifact explicitly has no admission or release authority.
An arbitrary structurally valid Runtime-v5-shaped JSON document is not a
construction capability.
Released activation still requires immutable human review and the later
admission boundary.

## Versioned profile and runtime boundary

The passing 47-profile registry is immutable.  The assurance increment adds
exactly two new profiles under a new registry identity:

1. a source-bound assurance RuntimeContract; and
2. one `F`/`R` assurance-composite schema.

The resulting registry therefore has 49 profiles.  A new component/effective
overlay selects its compiler, and a new RuntimeContract binds the unchanged
Runtime-v4 base, the 49-profile identity, the selected component binding, and
every exact source byte.  Neither existing Runtime-v4 nor the C6 wrapper schema
is widened or reinterpreted.

## Required controls

Positive controls cover the ordinary scalar two-receipt route and the A1
shared-receipt route.  Fatal controls replace all C4/C5, object-verifier,
solver, and writer entrypoints during assurance construction and fresh
resolution.

The implementation must reject at least:

- a claim and C6 wrapper from different routes, or from native closures whose
  shared exact artifacts disagree;
- exchanged `F/R` claim, support, C7, adapter, receipt, implementation,
  logical-coordinate, runtime, or semantic-subject references;
- an independent receipt that is not `PROVED`, lacks the complete applicable
  predicate trace, or repeats the primary implementation;
- an `R` assurance with no `F` parent or a discontinuous `F` claim/wrapper
  parent;
- a Runtime-v4 base that is not the claim's exact Runtime-v3;
- a raw or substituted Runtime-v5 document in place of the process-local
  capability issued by the fixed source-bound loader;
- missing source-bound Runtime, assurance, claim, wrapper, or logical
  dependencies;
- equal-address unequal-byte collisions, noncanonical bytes, unknown profiles,
  dependency cycles, and duplicate occurrence keys; and
- any claim of native N/context completion, admission eligibility, released
  authority, current-view membership, writer authority, or product authority.

## Science-first audit

- **Correctness:** the composite is minted only after full primary-claim and
  independent-wrapper validation, and every scientific cross-lane equality is
  checked explicitly.
- **Accuracy:** primary validity, C7 identity, independent C6 validity,
  assurance agreement, native N/context evidence, admission, and release stay
  separate typed propositions.
- **Completeness:** all applicable N/F/R coordinates, receipts, implementation
  identities, runtime lineages, and `F -> R` parent edges are retained; no
  coordinate, predicate, or route is sampled or truncated.
- **Rigor:** exact bytes and registered profiles decide the join; operational
  failure remains a non-verdict, and no resource budget changes the claim.

The ordered implementation is: define the two profiles and resolved join;
bind the 49-profile compiler through the next component/effective/runtime
overlay; pass scalar/A1 positive and substitution controls; then proceed to
native compact N/context and candidate admission.  No writer or product work
belongs in this increment.

## Implementation checkpoint

This increment now passes.  The unchanged 47-profile base is extended by the
source-bound assurance RuntimeContract and assurance-composite profiles at
registry
`closed-artifact-profile-registry-sha256-6ba5f29e7e53b1bd5a1c184fb2c8a4d78bba7803700dbb9b0e356c7f1daec612`.
Component-v18 (`3c0212adb3832feff511d9f5dcfe5140d21dee230972962e0a976903f50223aa`),
effective-v18 (`40a9b8e2cf774ec6902928b7a7f6c36801aeb6f24e32ac4eba3fc61de16c1c43`),
and Runtime-v5 (`5994a26bd84eae64f20ef42dd2263eeb43c613ccd2a0df299159aa9fc539b64f`)
bind the compiler, fixed runtime lineage, and exact selected source bytes.
These identifiers supersede the first passing assurance baseline because the
subsequent exact-byte static-import cache changed bound validator source bytes
without changing registry meaning or profile descriptors.

The integrated scalar two-receipt and A1 shared-receipt vertical passed:
unchanged-oracle primary C7, native 37-profile claim validation, fresh
independent C6 mathematics, native 47-profile wrapper validation, exact
cross-lane construction, and fresh 49-profile no-algebra replay.  The test
also rejected a scalar-primary/A1-C6 cross-route join, a raw Runtime-v5-shaped
document in place of the process-local capability, invented native N/context
evidence, old admission-v1/v2/v3 parsing, collisions, and a missing assurance
RuntimeContract.  No admission, release, current-view, writer, product,
category-identity, equivalence, family-exhaustion, or global-quotient authority
was granted.

The next scientific gates are native compact N/context and separately bound
claim validation, followed by a new candidate admission version.  Repeated
exact source-AST traversal is now reused only under an exact
`(repository-relative filename, raw bytes)` key.  The post-cache scalar/A1
integrated differential completed normally in 1229.59 s with unchanged
mathematics, registry identities, rejection controls, and authority boundary.
The remaining Runtime-v4 import/identity cost is a separate measured item;
source closure validation is never omitted.
