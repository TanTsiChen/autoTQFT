# Braided-TY V4 automorphism-quotient audit

Date: 2026-09-01

## Question and fixed evidence

The question is whether a future braided Tambara--Yamagami `V4` search may
verify fewer than all 64 labelled normal-form parameters without losing any
member of the declared parameter cover.

The audit fixes:

- the 64-point `braided-tambara-yamagami-v4-normal-basis@v1` stratum;
- the six elements of `Aut(V4) = GL(2,2)`;
- the complete exact `28/106/19` `N/F/R` constructor; and
- retained terminal result
  `finite-symmetry-terminal-complete-sha256-5f4c01993aaf7329396991301fbca60fe4c27348578995c0ea2992126d91719b`.

The completed 64-member campaign remains immutable. This audit does not
rewrite its denominator or result.

## Exact action and dynamic control

For each invertible binary matrix `A`, the audit independently pulls back the
bicharacter and quadratic refinement:

```text
chi_A(x,y) = chi(Ax,Ay)
q_A(x)     = q(Ax).
```

The Tambara--Yamagami `tau` sign and the final braiding sign are unchanged.
The two generator refinement signs are reconstructed exactly from `q_A` and
the diagonal of `chi_A`; no post-verification identity is used to define the
action.

The focused constructor control checks all `64 * 6 = 384` actions. For every
one, the transformed parameter is another unique point of the frozen stratum,
and its complete `N`, `F`, and `R` tables equal the original tables after the
same explicit relabelling of `V4`. Thus every orbit is a proved
pre-verification equivalence cover, not a heuristic deduplication.

The resulting twenty orbits by frozen member ordinal are:

```text
1; 2; 3,5,7; 4,6,8;
9; 10; 11,13,15; 12,14,16;
17,33,49; 18,34,50; 19,39,53; 20,40,54;
21,23,35,37,51,55; 22,24,36,38,52,56;
25,41,57; 26,42,58; 27,47,61; 28,48,62;
29,31,43,45,59,63; 30,32,44,46,60,64.
```

Their size distribution is four singleton, twelve three-member, and four
six-member orbits. Exact comparison with the retained terminal result shows
that these member sets equal its twenty SP2 identity classes one for one.

## Scientific and implementation boundary

This closes the mathematical feasibility audit for this selected cover:

- a future campaign may choose the least ordinal of each orbit as twenty
  representatives;
- it must retain the complete representative-to-all-64 mapping, so the 44
  skipped labelled presentations remain explicitly accounted for;
- every representative must still pass the ordinary exact verifier and
  identity path; and
- the old 64-member result remains the control denominator rather than a
  resume source or a database to rewrite.

The result establishes neither a global braided-TY family census nor external
novelty. It also does not permit a generic symmetry proposer to assume that
parameter automorphism orbits always equal category-equivalence classes. That
agreement is proved here only for this fixed `V4` stratum and independently
observed in its retained SP2 partition.

No new quotient framework is introduced by this audit. The exact action lives
only in the existing focused family control until a coverage-preserving
twenty-representative campaign has a named consumer.
