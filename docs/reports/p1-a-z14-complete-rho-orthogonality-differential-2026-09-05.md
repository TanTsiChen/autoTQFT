# Z14 complete rho-orthogonality coefficient-home differential

Date: 2026-09-05

## Outcome

PRES7 is mathematically positive on its complete fixed block and negative at
its preregistered implementation-retention boundary.  The degree-48 number
field returned the exact Kronecker delta for all 784 rho inner products.  All
sixteen stratified `QQBar`/field sample pairs also agreed exactly, and the
fourteen off-diagonal samples took 681.306 seconds in `QQBar` versus 1.120
seconds in the field, a 608.11x same-run speedup.

The process reached 17,117,741,056 bytes maximum RSS, above the fixed
9,703,620,608-byte ceiling.  The candidate therefore was not retained.  Main
commit `3355f3d5` restores the changed source and focused-test blobs exactly to
their accepted PRES6 values.  The restored focused control reproduces both
complete Z3+3 outputs and passes in 49.70 seconds with 1,203,699,712 bytes
maximum RSS and zero swaps.

This result proves that exact fixed-field arithmetic is suitable for the
complete rho-orthogonality proposition.  It does not qualify the current field
construction or allocation lifecycle for integration, admit a complete Z14
compile, produce a category, or open an LLM arm.

## Frozen boundary

The external diagnostic ran from candidate commit
`6cc7a90be413c1cb590e5d8635e2317b5b1b1a82`.  It consumed the unchanged
7,032-byte exact-invariant artifact with SHA-256
`6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`.
That artifact's earlier 239-equation exact validation remained a premise; this
run stopped after rho orthogonality.

The external probe is 11,167 bytes with SHA-256
`c507b10458ae738a5a7d5deace59a6f617d289f52301da27b52fcde2fa484c50`.
The complete 12,414-byte terminal log has SHA-256
`d1c9ff9a6e2a58172e4b90c08cc5ab985dac77e71f7e2e263be3f3b783b9834d`.
The pipeline and terminal-status file both returned zero.  These external
files are diagnostic evidence, not repository data or a resume unit.

## Complete coefficient alphabet

The 28 rho images and their adjoints contain 38,416 coefficient occurrences
and 406 distinct non-rational exact values.  PRES6's 331-value six-pair
alphabet was therefore not complete.  The complete minimal-polynomial degree
histogram is:

| Degree | Distinct values |
| ---: | ---: |
| 2 | 2 |
| 4 | 10 |
| 8 | 4 |
| 12 | 54 |
| 24 | 336 |

The relative constructor first reached degree 48 at merge 57.  It remained at
degree 48 through terminal merge 405; every later value returned
`already_contained=true`.  Construction nevertheless took 6,266.072 seconds
because those already-contained values still incurred a separate exact
minimal-polynomial factorization over the fixed field.  Descriptor generation
took only 0.074 seconds.  Exact coordinate replay then returned 406/406 in
212.527 seconds.

This separates the next method question from field discovery: the expensive
tail is repeated coordinate recovery inside an already complete field, not
continued extension of that field.

## Exact sample differential

Both diagonal controls retained 28 terms and returned exact one.  Every other
sample retained zero terms and returned exact zero in both representations.

| Pair | Block type | `QQBar` seconds | Field seconds |
| --- | --- | ---: | ---: |
| 1 x 1 | first/first diagonal | 0.390 | 0.358 |
| 15 x 15 | second/second diagonal | 5.212 | 0.112 |
| 1 x 2 | first/first | 0.183 | 0.055 |
| 1 x 8 | first/first | 0.051 | 0.051 |
| 1 x 14 | first/first | 0.177 | 0.056 |
| 1 x 15 | first/second | 30.739 | 0.050 |
| 1 x 21 | first/second | 42.922 | 0.050 |
| 1 x 28 | first/second | 44.622 | 0.050 |
| 15 x 1 | second/first | 39.977 | 0.050 |
| 21 x 1 | second/first | 39.359 | 0.051 |
| 28 x 1 | second/first | 40.018 | 0.051 |
| 15 x 16 | second/second | 136.156 | 0.216 |
| 15 x 22 | second/second | 24.257 | 0.102 |
| 15 x 28 | second/second | 136.589 | 0.215 |
| 8 x 22 | first/second | 61.021 | 0.061 |
| 22 x 8 | second/first | 85.235 | 0.063 |

The wide `QQBar` spread is itself operational evidence: block position, not a
single mean pair time, must inform later estimates.  The complete field block
returned 784/784 in 109.658 seconds.

## Runtime and resource evidence

| Measurement | Result |
| --- | ---: |
| Rho/input setup | 44.765 s |
| Value classification | 0.096 s |
| Relative field construction | 6,266.072 s |
| Exact coordinate replay | 212.527 s |
| Complete field block | 109.658 s |
| Script-measured total | 7,323.249 s |
| Whole-process wall time | 7,487.44 s |
| Maximum RSS | 17,117,741,056 bytes |
| Worker swaps | 0 |

RSS crossed the fixed ceiling during coefficient-home construction and rose
again while the complete field block allocated pair-local grouped products.
The terminal high-water mark does not by itself distinguish retained field
state, allocator reuse, and delayed garbage collection, so this report does
not claim a proved allocation-level cause.  It does establish that the
present whole-process lifecycle is unsuitable for retention despite its exact
arithmetic speed.

## Code decision and next boundary

The private complete-loop helper was a small structural extraction and the
default `QQBar` regression passed, but PRES7 bound code retention to the whole
exact/resource differential.  The resource gate failed, so the helper and its
focused test were removed without a compatibility wrapper.  The accepted
PRES6 coefficient-generic grouped evaluator remains the sole retained change.

The next bounded P1-A proposition is a new external fixed-workload
differential, not a full compile:

1. construct the observed degree-48 home only through the first complete
   prefix and keep all 406 values in the exact denominator;
2. test FLINT's existing `qqbar_express_in_field` relation finder as a
   coordinate proposer, with increasing precision and exact `QQBar` replay of
   every successful coordinate;
3. treat inability to return as operationally unresolved and retain the
   factorization route as the correctness baseline;
4. rerun the complete 784-pair field block with explicit bounded batch
   reclamation and identical exact/accounting checks; and
5. require material wall-time and RSS improvement before any integration or
   complete Z14 compile is reconsidered.

FLINT documents that a successful relation is rigorously checked while a
failed attempt does not prove non-membership.  That is the required authority
boundary for this proposed fast path:
[FLINT `qqbar_express_in_field` documentation](https://flintlib.org/doc/qqbar.html#c.qqbar_express_in_field).

No API selector, second Cuntz implementation, checkpoint/resume surface,
category claim, verifier result, identity, novelty, model allocation, release,
writer, or product authority follows from PRES7.
