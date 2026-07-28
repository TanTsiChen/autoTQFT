# 0021 — Exact distinct-point counting for nonradical child charts

Status: accepted (rule-evolution decision, 2026-07-27)

Builds on: [0013](0013-scope-axes-v1-deliverable-master-ordering-and-certificates.md),
[0016](0016-catalogue-equivalence-convention.md), and
[0017](0017-categorical-profile-separation-and-restart-semantics.md)

## Context

The full-ideal positive-child atlas decomposes the categorification locus into
determinant-localized charts and extracts exact `F`-tables from every
zero-dimensional leaf. Its earlier certificate used one number, `vdim`, both
as the quotient-algebra dimension and as the expected number of extracted
tables.

Those quantities agree for a reduced zero-dimensional algebra. They need not
agree for a nonradical ideal: `vdim` is scheme length and counts nilpotent
multiplicity, while the catalogue needs distinct geometric points. Requiring
`vdim == extracted` therefore made a mathematically valid nonradical chart
unresolved even when every distinct point had been extracted.

Silently treating scheme length as a point count would be worse: it could turn
an exact complete extraction into a false under-enumeration or encourage
duplicate catalogue entries.

## Decision

### D1. Bind scheme length and distinct points separately

Every zero-dimensional child leaf records:

- `vdim`: dimension of the finite quotient algebra over its characteristic-zero
  coefficient field;
- `distinct_points`: number of geometric points over an algebraic closure;
- `extracted`: number of distinct exact assignments that passed terminal
  reconstruction and verification; and
- `point_count_method`.

The certificate binds the model identifier
`scheme_length_plus_trace_form_distinct_points_char0@v1`.

### D2. Use exact extraction equality or the exact trace form

Let `A = K[x_1,...,x_n]/I` be the finite commutative quotient algebra over a
characteristic-zero field `K`. On a standard-monomial basis, construct every
multiplication matrix exactly and the Gram matrix

```text
T_ij = Tr_A/K(m_{b_i b_j}).
```

Because characteristic zero is perfect, the rank of this trace pairing is the
sum of the separable residue-field degrees. It therefore equals the number of
geometric points after base change to an algebraic closure.

If `vdim == extracted`, then the scheme-length upper bound together with that
many pairwise distinct, terminally verified exact assignments already proves
that the extraction is complete and that no nilpotent multiplicity remains.
This direct path does not assume in advance that the ideal is radical.

When the counts differ, the emitter computes the exact trace-form rank and
admits the leaf only if

```text
trace_form_rank == distinct_points == extracted.
```

### D3. Independent replay owns admission

The witness contains the complete reduced basis, standard-monomial basis,
generator bindings, and point-count model. Replay independently reconstructs
the quotient algebra and recomputes:

- basis membership and Buchberger identities;
- `vdim` from standard monomials;
- the exact trace matrix and its rank when required;
- the claimed distinct-point count; and
- the binding between each leaf and the terminal extracted tables.

An engine radical count may propose or diagnose. It cannot populate the
release-facing distinct-point claim.

### D4. Every failure remains nonterminal

A positive-dimensional leaf, incomplete extraction, trace-form failure,
coefficient-field failure, or replay mismatch leaves the atlas
`UNRESOLVED`. No such event supports emptiness, completeness, or a negative
categorifiability claim.

## Rejected alternatives

- **Require every child ideal to be radical:** excludes valid schemes and is
  not a theorem of the categorification equations.
- **Count `vdim` as tables:** confuses scheme multiplicity with geometric
  objects.
- **Trust a radical command from the primary engine:** does not supply the
  independent replay required by the project evidence policy.
- **Deduplicate extracted numerical points:** loses exactness and cannot prove
  that no point was missed.

## Required evidence for acceptance and rollout

Replayed before the 2026-07-27 rule decision:

1. A constructed nonradical quotient with scheme length four and one
   geometric point replays with trace-form rank one.
2. Leaves satisfying exact `vdim == extracted` continue to use the direct
   scheme-length equality path without assuming radicality.
3. Mutations of the model binding, trace rank, scheme length, extracted count,
   basis, or generator hash are rejected.
4. Atlas-level replay proves cover exhaustion and sums distinct extracted
   chart points, never scheme multiplicities. The subsequent shared exact
   equivalence quotient, not the atlas count, owns child-orbit identification.

Before genesis:

5. The strict positive/braided campaign is rerun after acceptance so no artifact
   minted under the old point-count semantics enters the final catalogue.

## Consequences

Nonradicality is no longer an implementation boundary for a
zero-dimensional child chart. It remains explicit scientific information:
scheme length is preserved rather than discarded, while catalogue completeness
uses the exact distinct-point theorem.

The scientific lead accepted this rule prospectively on 2026-07-27. Acceptance
does not upgrade an artifact minted under the old point-count semantics. The
strict positive/braided campaign must be rerun under this certificate model
before any such artifact enters the clean product catalogue.
