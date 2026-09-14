# Exact matrix pentagon prefix reuse across l

This report qualifies a loop interchange in the existing ordinary matrix
verifier, not a new verifier, complete-category result or universal speedup.
[Status](../../STATUS.md) owns current scientific results and
[the roadmap](../ROADMAP.md) owns subsequent work.

## Proposition and implementation

The matrix pentagon RHS in
[`Verify.jl`](../../prototype/jl/src/Verify.jl) contains the prefix

```text
P(h,s1,t1,r2) = sum_s2
    F(a,b,c;g)[(f,m1,m2),(h,s1,s2)]
  * F(a,h,d;e)[(g,s2,m3),(k,t1,r2)].
```

For fixed `(a,b,c,d,e,f,g,k,m1,m2,m3)`, neither factor nor the `s2`
range depends on `(l,n1,r1)`. The existing cache already reuses this sum
across `(n1,r1)`, but was recreated inside each `l`. Interchanging the input-row
and `l` loops extends that reuse, then discards the same local cache before
the next row. There is no family assumption or numerical tolerance.

Every supported external coordinate is still evaluated, including all-zero
contractions. The order of operations within each LHS/RHS is unchanged.
Traversal across coordinates changes: the first reported counterexample is
the first in that traversal, not a canonical representative of all failures.
Its exact coordinate and completed/total accounting remain required. Historical
results are not rewritten to match a later traversal.

This changes no input format, coefficient-field trust check, associator or
hexagon predicate, receipt schema, resume policy or completed database. The
production delta is one net line; 49 lines extend an existing regression test.
No executable file, wrapper, persistent cache or orchestration layer is added.

## Complete controls

Work key `z13-cross-l-block-7TnAMhAp` retains the controls and logs. Its immutable
baseline is `03d46162`. The source-derived candidate alters only the two loop
headers and cache lifetime; a syntax-tree comparison proves that this is the
actual main-kernel change, ignoring comments and line metadata.

- All 25,072 predicates across twelve complete arbitrary input tables compare
  both exact sides by coordinate: orders 1/2/3, zero/sparse/dense/complex values,
  all outer blocks and strict units. These tables are not positive categories.
  First-failure counts and observation exceptions are checked. QQBar controls
  pass in 34.60 seconds, maximum RSS 829,636,608 bytes.
- The same complete control set runs over an embedded quadratic-over-quadratic
  number field. Every LHS/RHS image agrees exactly with QQBar; candidate values,
  failures and observer behavior pass in 19.18 seconds, RSS 1,053,097,984 bytes.
- All 700 verifier/progress controls pass in 34.20 seconds. The complete
  independently constructed Rep(A4) N/F/R control, a scaled invertible
  associator's directly replayed counterexample and missing-F rejection pass
  in 23.91 seconds. The public Python matrix-object receipt passes in 19.49
  seconds. These are distinct controls, not claims of full independent
  qualification from one implementation differential.
- Frozen affected-code G0/G1 passes in 256.41 seconds, maximum RSS
  2,877,931,520 bytes and zero swaps. All 709 executable files and Julia
  Project/Manifest match the main candidate. Worker and watcher have ended.

## Fixed Z13 cost comparison

The fixed complete input has 209 N entries, 44,033 F entries and no R. Its spec
SHA-256 is `27d8f42c9aff79d0737b77ea7e63cd73496f3cc69f5b9477b9ed9b4ae4ab6dc0`.
The experiment evaluates the entire outer block `(rho,rho,rho,rho,g0)`:
33,124 external predicates by independent integer fusion-path accounting.
It is not a clipped prefix of that block or a full-category verification.

Both implementations share one checked relative coefficient home, including
all 229 original/conjugate values and a faithful embedding. Field preparation
returns in 742.70 seconds. A one-predicate strict-unit block warms both typed
kernels before serial baseline-then-candidate measurement. The timed regions
include all LHS/RHS contractions, recording and inert progress callbacks;
final exact-positive/equality checks and field preparation are outside them.
Input checking, associator verification, other outer blocks and receipt
production are not measured here. The original full native verifier ran
separately on unchanged source and ended during the candidate measurement.

| Complete block | Elapsed seconds | Cumulative Julia allocation bytes | GC seconds |
| --- | ---: | ---: | ---: |
| Baseline | 477.1971 | 508,871,240,416 | 2.6518 |
| Cross-l reuse | 433.6391 | 465,710,709,168 | 0.9099 |

All 33,124 coordinate pairs match exactly, and every LHS equals its RHS.
The normal-return sentinel and exit zero are present. This pair observes
9.13% less elapsed time and 8.48% fewer cumulative Julia allocation bytes;
allocation volume is not peak resident memory. Whole experiment time is
1,747.93 seconds, maximum RSS 8,882,126,848 bytes and zero swaps. Worker and
watcher have ended. The simple local reuse is retained on this qualification.

This is one serial pair, not a repeated isolated benchmark: the concurrent
full verifier ended during the candidate run. Scheduling, load and recording
overhead limit attribution and extrapolation. Do not infer a universal or
whole-verifier speedup, or equate reduced prefix multiplications with the same
percentage reduction in total time. A stronger performance claim needs a
matched repeated measurement; it is not a reason to rerun completed category
proofs or delay the public receipt/identity/retention boundary.

The first launcher used an incorrect local source path and failed before
algebra. The corrected launch reads the original complete source under a fresh
log; no partial algebra state or completed input was altered. Control scripts,
full logs and the immutable source remain under the work key. The algebraic
operation-count audit `z13-prefix-audit-f6djK97U` motivates the change but does
not replace this complete arithmetic comparison. Its equal peak cache counts
apply to its two selected Z13 blocks, not every possible fusion input.

## Separate complete native Z13 result

The original ordinary verifier in `structured-verifier-Zf9EiX`, frozen at
`e4fe8096`, returns `PROVED` on the same unchanged complete N/F input. Its
completed counters are exactly 3,264 associator blocks and 8,915,426 pentagon
predicates. The pentagon phase takes 24,584.25 seconds; whole-process time is
25,544.54 seconds, maximum RSS 13,748,355,072 bytes and zero swaps. The
normal-return sentinel is present; worker and watcher have ended.

This establishes the supplied complete fusion category's native validity,
not a result of the block-performance experiment. It is not independent
verification by a second algorithm. The input has no R; Python receipt
transport, scoped identity/retention, braiding/TQFT refinements, family coverage
and novelty are separate obligations. No partial verifier state was resumed
and no completed source or N/F data was rewritten.
