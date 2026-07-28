# 0017 — Categorical profile separation, intrinsic pseudo-unitarity, and restart semantics

**Status:** accepted
**Date:** 2026-07-25
**Supersedes:** the pseudo-unitarity/UMTC and bare-`(N,F,R)` non-unitary-MTC
interpretations in ADR 0009 D2 and ADR 0011 D5. Their classifier architecture,
scope hierarchy, exact-engine choice, and four-decision contract remain in
force. ADR 0024 makes the lower-rung preservation in D5 a general
claim-calibrated execution rule.

## Context

A full semantic audit found two independent overclaims in the historical
modular classifier.

First, it tested each object using the magnitude of one reciprocal F-bubble.
For a non-self-dual pair, a general nonzero vertex-basis gauge rescales the two
bubbles inversely. The individual values are not invariants; their reciprocal
product is.

Second, the classifier used pseudo-unitarity as if it proved existence of a
compatible positive dagger structure. Pseudo-unitarity supplies a canonical
spherical structure, but full unitarizability is a separate existential
proposition. Conversely, on the non-pseudo-unitary branch, bare `(N,F,R)` does
not contain the pivotal/spherical/ribbon witness required for a non-unitary MTC
claim.

The governing priority is scientific correctness, completeness, and accuracy.
Performance and memory are optimization objectives only and may not weaken a
profile, replace an unknown by a negative, or turn a finite search into a
global theorem.

## Decisions

### D1 — Rigidity is an explicit fusion-category predicate

Pentagon plus invertible associator blocks does not by itself certify a rigid
fusion-category presentation. After the based-ring duality gate, every simple
object must have a nonzero unit-to-unit duality bubble. A zero bubble is
`DISPROVED` for the fusion-category profile.

### D2 — Pseudo-unitarity is the intrinsic global-dimension equality

For each simple object,

\[
 |a|^2 =
 \frac{1}{\mathrm{bubble}(a)\mathrm{bubble}(a^*)}.
\]

The exact checker requires these squared norms to be positive real and computes

\[
 \dim(\mathcal C)=\sum_a |a|^2,\qquad
 \operatorname{FPdim}(\mathcal C)=
 \sum_a\operatorname{FPdim}(a)^2.
\]

`pseudo_unitary=true` means equality of these two exact algebraic numbers. It
does not mean a per-object magnitude comparison and it does not include a
monodromy-modulus test. The non-self-dual pointed `Z3` category under a
non-unit-modulus vertex gauge is a required regression.

This definition and the canonical spherical structure on a pseudo-unitary
fusion category follow
[Etingof–Nikshych–Ostrik](https://arxiv.org/abs/math/0203060).

### D3 — Pseudo-unitary MTC and UMTC are distinct profiles

On the pseudo-unitary braided branch, the canonical positive spherical
dimensions are the Frobenius–Perron dimensions. The checker derives the
canonical twist and modular data and verifies the exact ribbon/modular
identities. A nondegenerate result is:

```text
classification.type = MTC_pseudounitary
pseudo_unitary = true
unitarizability = UNRESOLVED
```

It becomes `UMTC` only when a compatible positive dagger/Hermitian-metric
structure is supplied or existentially constructed and exactly verified.
Uniqueness of a unitary structure when one exists does not prove existence;
see [Reutter](https://arxiv.org/abs/1906.09710).

### D4 — Non-pseudo-unitary `(N,F,R)` stops at the braided rung

Non-pseudo-unitarity is an obstruction to unitarizability. It is not an
obstruction to being a fusion or braided fusion category. The exact double
braiding determines the simple Müger center directly, so the current terminal
types are:

```text
nondegenerate_braided_nonunitary
degenerate_braided_nonunitary
symmetric_nonunitary
```

No twist, S matrix, central charge, `MTC_nonunitary`, or ribbon claim is derived
without explicit pivotal/spherical/ribbon data and its checker. Adding that
data requires a new versioned input contract, not an implicit reinterpretation
of `spec@v1` or `spec@v2`.

### D5 — Exact Müger center is primary; reconstructed S is a consistency check

Müger-center membership is decided from exact monodromy
$R^{ab}_cR^{ba}_c$. On the pseudo-unitary canonical-ribbon branch, degeneracy
of the reconstructed S matrix must agree with the direct center result. A
disagreement or failure of a derived modular identity is `UNRESOLVED` at the
stronger profile, while the already-proved lower braided rung remains valid.
It must not be reported as a new mathematical category or as `DISPROVED`.

### D6 — Input parsing is part of the scientific checker

The Julia checker independently enforces the complete cross-stack contract.
It rejects, rather than coerces:

- non-string labels and units;
- booleans or floating values used as fusion multiplicities or polynomial
  coefficients;
- algebraic-number objects with mixed or extra forms;
- nonfinite or ambiguous root selectors;
- noncanonical or out-of-range multiplicity indices; and
- contradictory metadata.

`unrecognised` yields `INPUT_INCOMPLETE`; a scalar `spec@v1` that declares
non-scalar data yields `UNSUPPORTED`. Batch wrappers may report these facts but
are not trusted to enforce them.

Numerical recognition proposes exact candidates only. A reducible polynomial
whose small residual is a product of near-factors is rejected unless one
irreducible factor independently and uniquely clears the declared precision
gate.

### D7 — Historical objects are immutable, but their effective labels are downgraded

Historical `UMTC` and `MTC_nonunitary` strings remain in append-only objects as
asserted evidence. Current consumers use a single compatibility function:

- field-less `UMTC` becomes
  `LEGACY_UMTC_CLAIM_REQUIRES_REVERIFICATION`;
- field-less `MTC_nonunitary` becomes
  `LEGACY_NONUNITARY_MTC_CLAIM_REQUIRES_RIBBON_REVERIFICATION`;
- `UMTC` is current only with
  `pseudo_unitary=true` and `unitarizability=PROVED`; and
- `MTC_pseudounitary` is current only with its explicit pseudo-unitarity and
  unitarizability axes.

At the audit snapshot the canonical KB contained 2,157 historical `UMTC` and
39 historical `MTC_nonunitary` assertions without those structured fields.
They are migration inputs, not current release counts.

### D8 — A clean full-DB restart is required after the semantic gates close

The final production DB is regenerated from the authoritative ring inputs and
solver-origin exact witnesses after:

1. the theory profile contracts and checkers are closed;
2. C4 global ideal/stratum coverage is closed;
3. F- and R-enumeration completeness and equivalence quotients are certified;
4. multiplicity-capable theory profiles in scope are implemented; and
5. the clean-run manifest, provenance pins, and validation suite are frozen.

The restart does not erase historical evidence. It writes new current objects
and supersession events, then rebuilds the derived query index. Running it
before these gates close would only create another scientifically stale DB.

### D9 — Ribbon refinements are data, not a derived label in the general branch

`equivalence@v1` currently identifies braided `(N,F,R)` presentations. Outside
the pseudo-unitary canonical-spherical branch, one braided category can carry
additional pivotal/ribbon choices. Those choices can change twists and TQFT
invariants, so a catalogue of ribbon/modular categories cannot collapse them
into the bare braided entry.

Before non-pseudo-unitary MTC coverage is claimed, the theory schema must choose
and version the hierarchy explicitly: a braided-category parent with
pivotal/spherical/ribbon refinements as certified children is the current
recommended shape. The checker must verify the refinement axioms, the solver
must enumerate every refinement up to the corresponding equivalence, and the
spine key must include the refinement orbit. The pseudo-unitary canonical
refinement is a theorem-backed fast path, not a proof that the general
refinement quantifier is absent.

The broader release quantifier is intentionally not decided by this ADR. The
follow-up proposal in
[categorical-refinement-profiles.md](../design/categorical-refinement-profiles.md)
also retains fusion-parent pivotal/spherical children and braided-parent
balanced non-ribbon children. ADR 0018 subsequently accepts that scope; this
ADR supplies its semantic guardrails.

## Consequences

- Old “verified unitary” counts are historical calibration results, not current
  UMTC counts.
- A twist-fingerprint match is valuable numerical/answer-key corroboration but
  cannot upgrade unitarizability or supply missing ribbon data.
- Bare braided-entry completeness and ribbon/MTC-refinement completeness are
  distinct quantified claims.
- The physical unitary-topological-phase catalogue is complete only when the
  compatible-unitary-structure profile is complete. A
  `MTC_pseudounitary` catalogue may be published earlier only under that exact
  name and with unitarizability residuals visible.
- Resource optimizations remain welcome, including the soft 8 GiB theory-side
  stress profile, but the unbounded exact route remains the semantic reference.
