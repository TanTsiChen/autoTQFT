# Modular-S Robustness and Validation Contract

## Authority and scope

This file is mandatory whenever
`lattice_numerics/library/dmrg/workflows/modular_s.md` is loaded. It adds
optimizer-robustness and matrix-quality gates. Where the two documents differ,
this file supersedes the single-start initialization rule in Stage 7, the
optimizer and validation-tolerance policy needed to make that multistart gate
mechanically reproducible, and the completion checks affected by those rules;
all other core workflow requirements remain authoritative.

This contract does not promote an implementation. Generated code remains
run-local until a separate review promotes a reusable component.

## Blind-oracle separation

Numerical generation and benchmark validation are two separate phases.

1. Generate the Hamiltonian, candidate states, ground-subspace selection, SWAP
   kernels, MES bases, and raw Modular-S matrix without reading a benchmark
   oracle.
2. Transactionally write and read back the canonical HDF5/JSON pair.
3. Record a SHA-256 digest of the sealed JSON sidecar and the HDF5 file.
4. Only when the user explicitly requested a benchmark, read the selected
   model's indexed benchmark oracle.
5. Compare without modifying, rescaling, symmetrizing, projecting, or replacing
   the raw matrix.

The generated solver and post-processor must not import, parse, or receive an
expected matrix, expected degeneracy, expected energy, or benchmark tolerance.
Benchmark data is available only to the separate comparator after step 3.

## Deterministic multistart MES search

The lowest-index projected coefficient-basis vector remains the primary
diagnostic seed, but it is never the only seed. A zero projected gradient at
that seed can be a non-minimal stationary point.

For every cut and every sequential MES column:

1. Project every canonical coefficient-basis vector into the current
   orthogonal complement. Keep every projection with norm greater than the
   declared seed-norm tolerance.
2. Add `max(32, 8*M^2)` deterministic dense complex seeds, where `M` is the
   ground-subspace dimension. Generate them from the versioned
   `dense_complex_v1` sequence, independent of machine state and expected
   results; project, normalize, and deterministically deduplicate them up to
   global phase.
3. Run the declared projected-gradient optimizer from every retained seed with
   identical settings.
4. Record every finite restart, including every nonconverged restart. If a
   restart cannot produce finite, schema-representable diagnostics, terminate
   the Modular-S analysis as `UNRESOLVED` and preserve the failure in the event
   log; do not silently discard it and continue. Never discard a converged
   restart because its answer is unexpected.
5. Select the converged restart with maximal purity. Break ties within
   `objective_tol` by the phase-fixed coefficient sequence and then by restart
   index.
6. Complete all restarts even when the primary seed terminates with zero
   accepted steps. If another restart improves purity by more than
   `objective_tol`, mark the primary stationary point as non-optimal.
7. Repeat the selected restart from the recorded initial coefficients and
   require phase-fixed coefficient and purity reproducibility within declared
   tolerances.
8. Record every restart's seed kind, seed index, initial purity, final purity,
   iterations, accepted steps, termination reason, gradient norm, convergence
   result, final objective change, and phase-fixed coefficient sequence. The
   quality-report `final_objective_change` is the same quantity recorded as
   `convergence_diagnostics.objective_change` for a selected raw-result
   restart. Record both the sequential search-column index and the final
   sorted-column index. For the repeated selected restart, record its
   phase-fixed coefficient sequence, purity, separate coefficient and purity
   errors, and their maximum. These fields make the tie-break and
   reproducibility arithmetic mechanically auditable after entropy sorting.

A cut passes the optimizer gate only when all `M` selected columns converge,
are orthonormal within tolerance, pass the stationarity guard, and reproduce
deterministically. Stable sorting and phase fixing remain those of the core
contract.

## Generic matrix-quality checks

Evaluate the raw convention-fixed matrix `S`; do not repair it before checking.

Record at least:

- `||S' * S - I||_F` for unitarity;
- `||S - transpose(S)||_F` for symmetry;
- the closest involutive permutation matrix `C` and `||S*S - C||_F`;
- the inferred vacuum row and column, with the criterion used;
- the maximum distance of every Verlinde coefficient from the nearest
  nonnegative integer, when the vacuum denominator is numerically safe;
- finite-value, dimension, and nonzero-denominator checks; and
- all explicit tolerances.

The generic quality tolerances are tracked-policy constants enforced by the
validator, not report-controlled inputs. They are a strict, additional
model-independent quality gate and may be tighter than a model benchmark;
passing the benchmark cannot relax them. The quality schema fixes the policy
version, policy origin, and scalar matrix tolerances. Optimizer objective and
gradient tolerances and scalar numerical-validation tolerances are fixed by
the versioned schemas and must equal the values sealed in the canonical
Modular-S result. Dimension-dependent and cross-field rules, including the
multistart count, seed order, selected-restart binding, and reproducibility
arithmetic, are enforced by the independent semantic validator. Changing this
policy requires a reviewed policy/schema revision and a new same-source smoke
gate; a result file cannot enlarge it. Model-owned benchmark tolerances are
intentionally not fixed by this generic schema: it validates only their
nonnegative structure, while the sealed-oracle comparator and semantic
validator bind their exact values after the raw artifacts have been hashed.

The closest charge-conjugation search must enumerate permutation matrices,
require `C*C = I`, and report the selected permutation. The Verlinde check must
use the unmodified raw matrix. If a generic invariant cannot be evaluated,
record `UNRESOLVED`; do not silently mark it passed.

Write these checks and the optimizer-restart evidence to
`outputs/modular_s_quality.json`, validated against
`lattice_numerics/library/dmrg/schemas/dmrg-modular-s-quality-v1.schema.json`.

## Model benchmark comparison

Load a model benchmark only when it is indexed and explicitly requested. The
benchmark owns its allowed equivalences and tolerances.

For `toric_code_modular_s_v1`, exhaustively evaluate the allowed independent row
and column permutations. For each permutation, determine only the allowed
unit-modulus row and column phase gauges; do not allow amplitude rescaling.
Report the best transformation, maximum elementwise error, Frobenius error,
and every invariant error. Preserve the reference ordering and the raw
numerical ordering in the report.

Expected ground-subspace dimension and energy data are benchmark checks only.
They must not be used to choose the numerical ground group. A production
benchmark must request at least one candidate above the expected ground group
so that the numerical grouping is tested against an observed separation rather
than truncated at the requested state count.

## Completion semantics

For an ordinary Modular-S request, completion requires the core result schema,
the quality report, the multistart optimizer gate, and all generic
matrix-quality checks that are applicable to pass.

For an explicitly requested model benchmark, `COMPLETED` additionally requires
the indexed benchmark comparison to pass. A structurally valid matrix that
fails the benchmark is retained with terminal state `OUTPUT_INVALID` for that
objective. Missing capacity, ambiguous subspace selection, unsafe denominators,
or an unavailable comparator is `UNRESOLVED`, not a fabricated pass.

The final report must include the raw matrix, optimizer restart counts,
stationarity-guard result, generic invariant errors, benchmark transformation
and errors when applicable, sealed-artifact digests, and repository-relative
paths.
