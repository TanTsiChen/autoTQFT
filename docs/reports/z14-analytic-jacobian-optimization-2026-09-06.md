# Complete-residual Jacobian optimization and Z14 precision controls

This dated method report records implementation
`e89caea2fe26d2ec5602738666c0c1305b84016f`. The owner is
[CyclicNearGroupSeedExactification.jl](../../prototype/jl/src/CyclicNearGroupSeedExactification.jl).
The subject is numerical seed refinement against all `1 + 3n + n^2` original
complex residuals, hence 239 at `n = 14`. Numerical convergence does not
establish exact invariants, complete N/F/R, a category, or family coverage.

## Method change

The solver differentiates normalization, Fourier, conjugation,
autocorrelation, and cubic equations analytically. For each real parameter
direction it contracts the Wirtinger derivatives with `db` and `conj(db)`.
Cartesian, paired-phase, and affine-linear parameterizations supply their
own tangents; zero tangents skip unnecessary contractions. The affine-linear
route already uses the linear source equations to reduce the positive Z14
branch to three real parameters. No source residual is removed from the
least-squares objective or convergence check.

All three public refinement APIs now default to `jacobian_method=:analytic`.
The central-difference implementation remains available for differential
checks. The frozen v1 slot evaluator explicitly requests `:central`, matching
its declared plan; neither historical plan nor checkpoint bytes are changed.
The complex-modulus target, damping policy, and step-resolution boundary are
fixed in the comparison. Counts distinguish actual residual evaluations from
Jacobian builds. Invalid damping rejects and unexpected solve errors propagate.

## Matched original inputs

A clean detached copy of the implementation ran the four original
`z14-plus-14-p1-q13-c1` mechanical directions serially through `refine_b_seed`,
once per Jacobian method. Both methods used 256-bit arithmetic, a `2^-72`
target, 80 iterations, and at most 4,500 residual evaluations. One warm-up
iteration per route and method was excluded from the following measurements.
Every returned approximation was reconstructed and independently evaluated
through the public full-residual API at 256 bits.

| Mechanical direction | Central seconds | Analytic seconds | Maximum complex residual, both methods |
|---|---:|---:|---:|
| uniform-linear-grid | 17.825490 | 4.528511 | 0.3794979892503669 |
| uniform-cyclic-grid | 18.089521 | 4.553020 | 0.3670824110058910 |
| branch-linear-ramp | 18.237867 | 4.617553 | 0.3670824110058910 |
| branch-quadratic-alternating | 18.113626 | 4.576004 | 0.3794979892511976 |

All eight calls return `ITERATION_LIMIT` after 80 Jacobian builds. Per input,
residual evaluations fall from 4,241 to 81. Total measured solver time falls
from 72.266504 to 18.275088 seconds, a factor of 3.95 in this run. Cumulative
Julia allocations fall from 110,619,702,384 to 21,145,055,856 bytes; these are
allocation totals, not peak memory. The complete comparison command takes
101.56 seconds, peaks at 818,397,184 bytes RSS, and reports zero swaps.

This is a speed improvement with unchanged numerical outcomes. The
[fixed-branch certificate](z14-first-branch-residual-obstruction-2026-09-06.md)
already excludes the requested precision on this particular branch; these
four historical failures have not become successes.

The same comparison also retains the existing `p1-q27-c1` phase control
(turns `0/13` through `5/13`, self-inverse sign 1) and its linear refinement.
Both methods converge to maxima about `2.40e-32` and `1.32e-22`, respectively.
Phase evaluations fall from 196 to 16 and linear evaluations from 43 to 7;
the corresponding times are 0.736 to 0.230 and 0.175 to 0.139 seconds.

## Four positive precision controls

After implementing the optimization, the four direction recipes from
`mechanical_polar_seed_directions` were separately selected on
`z14-plus-14-p1-q27-c1`, materialized at 256 bits, and passed to
`refine_linear_b_seed` with the same precision, target, and budgets above.
There is no seed substitution within this four-control denominator. These
are new numerical controls and do not replace any frozen campaign slot.

| Mechanical direction | Maximum of all 239 residual moduli | Residual evaluations | Jacobian builds | Seconds |
|---|---:|---:|---:|---:|
| uniform-linear-grid | 5.229505297951123e-25 | 14 | 8 | 0.324331 |
| uniform-cyclic-grid | 3.636602908969426e-27 | 8 | 7 | 0.160131 |
| branch-linear-ramp | 4.270601641016122e-26 | 8 | 7 | 0.221964 |
| branch-quadratic-alternating | 9.853822468456417e-25 | 7 | 6 | 0.137955 |

All four return `CONVERGED`; the public full-residual replay agrees with each
reported maximum. Total solver time is 0.844381 seconds; the complete command
including loading and replay takes 7.29 seconds, with 817,053,696-byte peak
RSS and zero swaps. This measurement has no excluded warm-up. An earlier
scientifically successful invocation had wrapper exit 1 because the sandbox
denied the timing utility's system-statistics query. A subsequent invocation
omitted the required source-directory argument and failed before numerical
work. Both logs were preserved; the complete corrected invocation above has
terminal exit 0 and recomputes all four controls from their inputs.

The permanent
[exactification control](../../prototype/jl/cyclic_near_group_seed_exactification_test.jl)
now checks these four outcomes with tighter limits of 20 iterations and 100
residual evaluations, asserting `CONVERGED`, all 239 residuals, and maximum
modulus at most `2^-72`. No exactification of these four outputs was attempted.

## Validation and retained observations

The focused exactification control passes 169 assertions in 34.0 seconds.
It includes full-row, full-parameter analytic/central derivative comparisons
at nonsolutions for Z5 and Z14 across all three parameterizations, the complex
acceptance boundary, and retained Z3/Z5 exact reconstruction controls. The
slot-evaluation control passes 44 assertions in 22.1 seconds, including the
explicit central-method binding and unchanged bytes on observation failure.

The full G0/G1 development gate passes on the clean frozen implementation in
243.22 seconds, with peak RSS 2,830,843,904 bytes and zero swaps. The 12 new
assertions for the four precision controls were added after that gate; the
169-assertion focused run covers this test-only addition. Solver source is
unchanged from the gated commit.

Local bounded-run observations are identified by SHA-256:

| Observation | SHA-256 |
|---|---|
| Matched comparison driver | `a4ec5ea67a9ed07dafab729806a5134ce0415127a5bca90d8f6ad7cb9c878e6b` |
| Matched comparison transcript | `9a73aaadcedd6a2b76c5752a52bcca567eddc481a319ab8e12e215ddb92d6c61` |
| Four-control driver | `fc01687779c5586de9d12c4eb03557dde6759cf8a484d8998b4cbb19e0460bab` |
| Successful four-control transcript | `91821e41576aaaf5ad1bea34d234f075cd83e984fda242c4c01fe192b44fb250` |
| Development-gate transcript | `5aaf474cd725aca43229c24507b727ab90a10fcd0977f20576d42c0496c0b6c2` |
| Each successful terminal exit file, containing `0` and a newline | `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa` |

An authorized Claude Code call requesting `claude-fable-5-1[1m]` returned a
formula-level review of the original branch and diagnostic residuals. Its
recommendations to exploit the linear subspace and replay every original
complex residual agree with the implemented checks. It did not receive or
review the new source diff. Its unverified mathematical suggestions and
runtime predictions are not acceptance evidence.
