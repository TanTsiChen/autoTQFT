# rings/ — retained finite based-ring canon

This is complete **N-only** evidence for ranks 1–7 with fusion coefficients in
`{0,1}`, not a category database or a limit on symmetry/method research.
Producing snapshot `703d0b8` generated and freshly replayed all 115 based rings
in that finite window, with grade `REPLAYED_FINITE_WINDOW_EXHAUSTION`.
It does not claim categorifiability, complete N/F or N/F/R, or larger-rank or
larger-multiplicity coverage.

Each `rings_rank<n>.json` is a `rings@v2` member. The complete seven-member set
is bound by `category_l0_canon_v1.json` and its recorded cross-rank release.
The current owner is [`autotqft.search.rings`](../prototype/autotqft/search/rings.py):
`load_canon()` checks that whole set and independently checks every based ring
and canonical identity before returning any member. It neither reruns native
enumeration nor compares the producing source/runtime with today's environment.
See the [read-only command](../docs/guides/finite-search.md#finite-based-ring-enumeration-and-canon)
and [mathematical scope](../docs/design/ring-enumerator.md).

Fresh enumeration uses the same Python owner with the native
`RingSearch.jl` kernels. Attempt recovery can reuse only whole completed,
checked subtrees under the same attempt conditions; interrupted subtree work
is recomputed. Those conditions do not apply to completed canon reads.
Release construction and `canon-promote` are separate, explicitly authorized
writer operations, not recovery or ordinary research checks. Do not manually
edit or regenerate the original canon during a refactor. Retired writers,
native control owners and `rings@v1` formats remain recoverable from Git;
they are not current entrypoints or compatibility fallbacks.

The retained [reconciliation annex](../prototype/fixtures/enumerator_reconciliation.json)
compares these rings with the selected AnyonWiki corpus through independently
implemented canonical keys:

| rank | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| count | 1 | 2 | 4 | 10 | 16 | 39 | 43 |
| vs corpus | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | (all EXACT MATCH)

This is equality of the selected based-ring lists, not category equivalence,
external-database exhaustion or novelty. Any larger window needs a named
scientific purpose and its own complete evidence; it is not an automatic
prerequisite to the [matrix research release](../docs/ROADMAP.md#first-matrix-research-release).
