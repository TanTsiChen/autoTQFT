# C1: applicability of finite spectral and modular comparisons

27 December 2026. Owner: full-chain comparison. Baseline:
`86193a3a421e22ea33d8e792b3f38f557b606df0`.

This is the first bounded C1 delivery under [#648](https://github.com/TanTsiChen/autoTQFT/issues/648)
and [#754](https://github.com/TanTsiChen/autoTQFT/issues/754), addressing
[#725](https://github.com/TanTsiChen/autoTQFT/issues/725) and
[#745](https://github.com/TanTsiChen/autoTQFT/issues/745). It preserves the
meaning of numerical results available to the target-aware researcher.

## Baseline reproductions

The direct comparison entry reproduces both reported failures on current main.

| Input | Numerical fact | Baseline comparison |
| --- | --- | --- |
| Torus prediction q=2, no returned prefix | `prefix_not_returned` | `compared` |
| Same total prediction, one conserved sector | `global_sector_ordering_unavailable` | `compared` |
| Same prediction, complete four-level spectrum | `finite_spectral_estimates_available` | `compared` |
| Fibonacci generator control, invariant nonorthogonal frame | `finite_overlap_projection`, `finite_overlap_estimate` | `compared`, matched branch `compared_conditionally` |
| Same frame and action followed by a 0.06-radian rotation out of its span | `failed_subspace_checks`, `finite_decomposition_only`; leakage about 0.06062 | Also `compared`, matched branch `compared_conditionally` |

The spectral control uses energies `(0, 0.03, 1, 1.1)` and the existing
complete-spectrum producer. The modular control uses the Fibonacci S and
twists, an embedded `U*S^-1` action, and two normalized columns with overlap
0.025. The original measurement remains unchanged by comparison. These are
finite calculation controls, not microscopic topological-order realizations.

The spectrum helper already calculates requested-prefix applicability, but
its outer status ignores that result. The modular helper retains the
producer's failure status only as context, while assigning comparison
availability from the supplied label correspondence. Size-series publication
also copies the last point's status. Assessment then consumes those statuses
as if they identified available observations.

## Planned repair and boundary

1. Use the existing requested-prefix analysis to report whether the selected
   finite comparison is available. Preserve predicted counts, all returned
   prefixes, original estimates and unavailable reasons. A small or unresolved
   positive gap is not missing data; finite estimates do not require a
   favorable splitting-to-gap ratio or blind-screen selection.
2. Match total predictions to globally ordered spectra and parity-resolved
   predictions to the corresponding whole parity space. An optional explicit
   assignment of the even product eigenvalue supplies the physical
   correspondence for a single conserved product grading. Additional fixed
   charges or momentum restrictions do not establish the whole parity space.
   Keep this correspondence a declared hypothesis, not an inferred identity.
3. Preserve modular matrices and discrepancies from failed decompositions as
   diagnostics. Only the producer's conditional candidates and retained
   finite-overlap estimates are available modular observations. Do not change
   projection tolerances, repair matrices, choose a vacuum from agreement, or
   classify every nonorthogonal frame as failed.
4. Aggregate size-series availability from its points, preserving mixed cases
   and the identity of each actually compared point. Carry applicability into
   the existing quantity-only discrimination check. Unavailable comparisons
   provide no measured distinction; independently reasoned scientific reports
   remain available through their existing path.
5. Preserve original receiving, evidence bindings and cold feedback. Reading
   completed records does not recalculate numerics or rewrite their contents.

Theory retains prediction mathematics. Numerical research retains spectral
coverage, projection checks, estimates and their scientific meaning. C1 owns
the interpretation of those existing statuses by the comparison helper.
Independent target intake (B), broader assessment design (C2), new numerical
extractions (D) and historical investment filtering are outside this repair.
Other #724 findings require separate reproduction before joining this scope.

## Validation plan

- Reproduce the failing baseline and retain valid finite controls.
- Test missing prefixes, unestablished ordering, incomplete parity coverage,
  matched and mismatched parity, geometry, missing exterior levels, and
  available estimates including small gaps and unselected prefixes.
- Test orthonormal, invariant nonorthogonal, leaking and mixed modular
  branches. Retain their matrices and diagnostics without target fitting.
- Exercise public Worker comparison, assessment, feedback and reopening,
  including a size series whose final point is unavailable and the reversed
  order. Test that failed quantity-only comparisons cannot distinguish two
  hypotheses, while useful finite observations remain accessible.
- Run affected comparison/handoff tests and the common/full-chain gate.
  Obtain independent review of the final implementation. Scripted interface
  controls do not establish improved autonomous research judgment; that
  remains the separate actual-agent qualification in #754.

## Delivery status

Baseline diagnosis and the bounded design are complete. Implementation and
the affected-path validation above are pending at this design checkpoint.
