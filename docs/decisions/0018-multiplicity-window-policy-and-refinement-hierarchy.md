# 0018 — Multiplicity-window policy and categorical-refinement hierarchy

**Status:** accepted
**Date:** 2026-07-25
**Depends on:** ADR 0013 (finite certified-completeness windows and multiplicity
inside the theory completion bar); ADR 0017 (profile separation and restart
semantics)

**Successor clarification:** ADR 0031 replaces presumed universal source-
object identity with native-profile record reproduction. The `m_external`
census still ranges over the complete pinned rank-at-most-6 record union. If a
record does not uniquely determine its exact fusion tensor, the census must
exhaust its compatible exact N-level fiber or remain unresolved; it may not
guess one category or shrink the multiplicity bound.

**2026-08-16 execution checkpoint:** the first exact preflight over all 3,848
pinned records is `UNRESOLVED`, so `m_external` is currently null. The 1,856
exact-N singleton records contain 1,855 multiplicity-one tensors and one
multiplicity-two tensor, but 116 in-window compatible exact-N fibres and 22
rank memberships remain unresolved; 1,854 records lie outside rank at most 6.
Thus two remains an observed subset maximum and historical hypothesis only,
not a configured window cap or census result. This checkpoint implements D1;
it does not amend the decision.

## Context

The multiplicity capability previously lacked its first quantifier: supporting
matrix-valued F/R data for a supplied fusion ring does not enumerate the fusion
rings to which the capability applies. A release therefore needs a finite,
versioned `(rank, maximum fusion multiplicity)` proposition and a replayed
exhaustion certificate for its ring list.

To avoid confusing a tensor-entry bound with rank, particle number, equation
count, or a numerical truncation, this ADR uses
`fusion_multiplicity(N) = max_{a,b,c} N^{ab}_c`. The symbol `m_external`
denotes the maximum of that quantity over the selected external census.

The v1 certified-completeness target is rank at most 6. In the decision-time
external-validation snapshot, the two explicitly multiplicity-deferred rows were
the rank-6 `(G2)_3` object and the rank-5 neutral factor of `(A2)_4`. Independent
Kac–Peterson/Verlinde recomputation gives maximum fusion multiplicity 2 for
both. This made `m_external = 2` the decision-time external-reproduction hypothesis, not
a theoretically distinguished boundary. The historical signature ledger is
not a lossless object-level union, so it cannot finalize that cap.

ADR 0017 also left one release-scope quantifier open. Bare `(N,F)` and
`(N,F,R)` data are parent objects, not implicit pivotal, spherical, balanced,
ribbon, or compatible-unitary structures. Omitting those refinements would
produce a catalogue complete only for parents while overclaiming completeness
for the TQFT-bearing children.

## Decisions

### D1 — The first multiplicity cap is fixed by a lossless pinned-source census

For the rank-at-most-6 v1 slice, define:

```text
m_external =
  max max_{a,b,c} N^{ab}_c
  over every exactly reconstructed source object of rank <= 6
  in the losslessly enumerated pinned object-level union of AnyonWiki,
  Gannon--Hoehn--Yamauchi, and the versioned local Kac database
```

Every source row must be accounted for. If its exact fusion tensor cannot yet be
reconstructed, the census is incomplete rather than assigned a smaller
multiplicity. The first external-reproduction window is then
`rank <= 6, fusion_multiplicity(N) <= m_external`.
Kac is not an online database, but its versioned generated records are a third
external-database membership set. A Kac/Gannon--Hoehn common generation mode is
recorded in the evidence graph and cannot be counted as an independent
confirmation; it does not remove either record from the census.

The decision-time evidence gave the provisional hypothesis `m_external = 2`.
The 2026-08-16 checkpoint above supersedes its current-status meaning: the
pinned lossless census remains unresolved and may confirm or increase that
value before the release proposition is frozen.

### D2 — External reproduction is followed by deliberate discovery expansions

The ring enumerator must exhaust bounded nonnegative-integer fusion tensors in
each declared window, with exact associativity, unit, duality/Frobenius
constraints, canonicalization, durable subtree artifacts, and independent
cover replay. External lists remain reconciliation evidence, never the ring
enumerator.

After the complete external rank-at-most-6 slice is reproduced or explicitly
refuted, the project deliberately raises the multiplicity cap beyond
`m_external` to search outside the corpus frontier. Each higher cap is a new
versioned proposition and exhaustion campaign. The expansion schedule is
chosen from measured enumerator/solver evidence, but performance cannot lower
the proof bar.

“The complete external union” is always relative to a declared rank slice. The
unbounded-rank external corpus cannot be claimed reproduced by a rank-at-most-6
window.

No finite maximum fusion multiplicity is a permanent theory boundary. The long-term theory program
is an expanding sequence of certified finite windows with no fixed
multiplicity ceiling. Resource exhaustion may slow an expansion or leave it
`TIMEOUT`/`UNRESOLVED`; it may not convert the latest completed cap into a
scientific assertion that larger multiplicities are absent or out of scope
forever.

### D3 — Fusion and braided presentations are parents with complete refinement children

For every admitted fusion-category parent in the declared parent window, the
catalogue enumerates every pivotal-structure orbit and classifies every child
as spherical or non-spherical.

For every admitted braided-category parent in the declared F/R window, the
catalogue retains every balanced child and enumerates every ribbon-structure
orbit. Balanced non-ribbon children remain classified rather than disappearing
from the database. Ribbon children are further classified by their exact Müger
center and modularity.

A zero-child result is a quantified theorem and needs an exhaustive exact
refinement certificate. Failure to find a child remains `UNRESOLVED`.

### D4 — The pseudo-unitary canonical child does not collapse the refinement quantifier

The canonical positive spherical structure of a pseudo-unitary fusion category
is a distinguished theorem-backed child and an exact fast path. It does not
delete other pivotal or spherical orbits. Existing `spec@v1` and `spec@v2`
records embed as parent data only; no omitted refinement is inferred.

### D5 — Compatible unitarity is an independent proved axis

Pseudo-unitarity does not prove existence of compatible positive Hermitian
forms. A current `UMTC` classification requires a supplied or constructed exact
compatible-unitary witness. Uniqueness results conditional on existence may
deduplicate category-level structures, but may not be used as existence proofs.

### D6 — Child equivalence and completeness are versioned together

The refinement schema, basis-change laws, joint parent/refinement equivalence,
child spine key, exact checkers, and replayable completeness witness form one
rule release. The same child reached through multiple construction paths is
stored once with multiple provenance edges. Historical profile labels remain
evidence assertions until they replay through this release.

## Consequences

- A pinned lossless source census fixes `m_external` before `T-49` freezes its
  first ring-enumeration proposition. The current value 2 remains provisional.
- `T-49` implements the resulting rank-at-most-6 external-reproduction
  quantifier only after the matrix checker and nonabelian quotient design close,
  then expands beyond `m_external` in separately versioned campaigns.
- `T-UNIT-RIB` implements the full pivotal/spherical and balanced/ribbon child
  hierarchy plus the compatible-unitary witness axis.
- The accepted scope does not approve a particular solver, certificate format,
  or generated scientific result. Those still pass the ordinary rule-evolution
  and evidence-admission machinery.
- The full database restart remains blocked until these capabilities and every
  earlier completeness gate are implemented and replayed.
