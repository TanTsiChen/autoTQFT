# Z14 relative coefficient-home feasibility

Date: 2026-09-05

## Outcome

The fixed Z14 exact-arithmetic diagnostic is positive at its preregistered
scope. Carrying the six selected Cuntz rho-orthogonality products in one exact
degree-48 number field preserves every exact result and reduces the five
off-diagonal pair core from 218.141 seconds under `QQBar` to 0.349 seconds, a
625.09x same-run speedup. Relative to the separately protected 196.425-second
`QQBar` baseline, the speedup is 562.86x. Both exceed the fixed 5x threshold.

The coefficient home is expensive but plausibly amortized by the complete
28-by-28 orthogonality block. Exact construction took 5,175.121 seconds and
exact coordinate replay took 201.315 seconds. The same-run per-pair means place
the break-even point near 124 off-diagonal pairs; using the lower protected
`QQBar` mean gives a conservative point near 138, still below the 756
off-diagonal pairs in the full block. Projecting that protected mean gives
29,699 seconds for those 756 pairs, versus 5,429 seconds for construction,
replay, and the projected field pair core.

This establishes representation and integration feasibility only. It is not
a complete Z14 construction, verifier result, category, model result, resume
unit, retained implementation, or release action. The external diagnostic
changed no repository source. A separate fixed-workload experiment must
qualify the smallest shared coefficient-generic Cuntz seam before any code is
retained or a full Z14 run is admitted.

## Fixed input and method

The diagnostic ran from frozen commit `52e97463` and consumed the unchanged
7,032-byte exact-invariant artifact with SHA-256
`6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`.
It did not replay the artifact's 239 source equations. That earlier formal
validation remains the premise; the diagnostic decoded the exact coordinates,
constructed the unchanged rho images, and fixed the pairs to diagonal control
`1 x 1` plus off-diagonal `1 x 15` through `1 x 19`.

The six pairs contain 8,428 coefficient occurrences and 331 distinct
non-rational exact operand coefficients. Their minimal-polynomial degree
histogram is:

| Degree | Distinct values |
| ---: | ---: |
| 2 | 2 |
| 4 | 9 |
| 8 | 2 |
| 12 | 48 |
| 24 | 270 |

The existing non-default `embedded_relative_candidate@v1` constructor formed
one degree-48 field and returned exact coordinates for all 331 values. Every
coordinate was embedded back into `QQBar` and compared literally with its
source value before pair evaluation. The grouped word reduction was identical
between representations; only coefficient arithmetic changed.

## Exact differential

| Pair | `QQBar` seconds | Number-field seconds | Retained terms |
| --- | ---: | ---: | ---: |
| 1 x 1 | 0.436 | 0.469 | 28 |
| 1 x 15 | 37.845 | 0.118 | 0 |
| 1 x 16 | 53.302 | 0.059 | 0 |
| 1 x 17 | 43.231 | 0.057 | 0 |
| 1 x 18 | 38.745 | 0.059 | 0 |
| 1 x 19 | 45.018 | 0.056 | 0 |
| **Five off-diagonal pairs** | **218.141** | **0.349** | **all exact zero** |

The diagonal scalar was exact one in both representations. Every
off-diagonal scalar was exact zero in both representations, and every field
scalar embedded back to the corresponding `QQBar` scalar exactly.

## Resource and observability evidence

| Measurement | Result |
| --- | ---: |
| Input/rho setup | 45.413 s |
| Value classification | 0.097 s |
| Relative field construction | 5,175.121 s |
| Exact coordinate replay | 201.315 s |
| Script-measured total | 5,642.873 s |
| Whole-process wall time | 5,814.63 s |
| Maximum RSS | 9,703,620,608 bytes |
| Swaps | 0 |

Internal observations distinguish the remaining bottleneck from a stall. The
field first reached degree 48 at relative merge 32 and stayed there. Most
later degree-24 values were already contained, but each still incurred an
approximately 18--22-second exact factorization in that field; certified root
isolation itself normally took only tens of microseconds. The next performance
question is therefore repeated exact factorization or earlier construction
from the invariant coefficient alphabet, not root isolation and not another
local `QQBar` product micro-optimization.

The progress callback was intentionally external to repository source. Its
factor-root return boundary proved too chatty after the field stabilized, and
the 201-second coordinate replay had only a terminal report. A retained
integration should use the existing dynamic stage protocol at merge and
coordinate-batch boundaries, without printing every factor or adding another
monitoring framework.

The complete 99,762-byte transcript has SHA-256
`b955827f245f977d8a0a3217b7c01615033807766f9dcbf6190a75c957660b17`.
It remains outside the repository.

## Code decision and next boundary

The feasibility gate passes, but it grants only permission to consider
repository genericization. The next increment must be separately
preregistered and remain inside the existing Cuntz construction owner:

1. expose one shared coefficient-generic grouped-word arithmetic seam instead
   of adding a parallel Cuntz implementation;
2. replay the same six exact pairs through both `QQBar` and the number field;
3. retain exact coordinate, scalar, and complete accounting checks;
4. measure construction, replay, pair time, RSS, and zero-swap behavior; and
5. remove the candidate if it duplicates the arithmetic owner, weakens the
   exact path, or fails its fixed resource gate.

Only after that bounded integration passes should a separately admitted full
28-by-28 orthogonality differential be run from a frozen safe copy. A full
Z14 category compile remains outside this result.
