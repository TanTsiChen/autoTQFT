# Complete dense prefix precision

Complete dense ED already retains every ordered energy, eigenvector residual,
orthogonality defect and coefficient-conversion estimate. Its public prefix
catalogue previously left every state's precision unassessed. New ordinary
plans now freeze a subspace tolerance and use those existing diagnostics to
assess each prefix. No eigensolver or Hamiltonian arithmetic changes.

## Numerical proposition

For an isolated prefix of q columns, use the existing shared floating estimate

```text
leakage = norm_2(r_i + conversion * sqrt(1 + orthogonality), i <= q)
          / (sqrt(1 - orthogonality) * covered_gap_lower_estimate).
```

The complete-spectrum energy radius includes conversion error, and gap
subtraction retains its roundoff allowance. A missing or unresolved separation
cannot support an isolated prefix. A full-rank N-column frame spans the entire
N-dimensional finite product space with zero exterior leakage; this says
nothing about an isolation gap. Neither case selects GSD, a bulk gap or a
topological manifold. These remain floating estimates, not certified interval
arithmetic. The allocation ratio does not change the precision assessment.

An explicit `subspace_tolerance` in the retained screening policy selects this
assessment. Old catalogues without that key reproduce their original bytes
and unassessed precision. New dense plans use the effective numerical study or
experiment tolerance, including forced dense execution; restoring the frozen
plan retains that value. The existing default is reused. Selected-sector dense
requests also retain an explicitly supplied tolerance under forced dense
selection.

## Independent and adversarial qualification

A three-level complete frame rotated by `1e-4` across a `1e-9` gap has small
backward error but fails the requested `1e-7` accuracy for its first direction.
Its two-state span passes. Exact degeneracy, coefficient conversion, invalid
residual accounting, global orthogonality, missing exteriors and full-space
spans are separately checked. Changing the allocation ratio leaves all state
precision estimates unchanged.

Metadata-only reassessment of the actual blind entanglement episode checks
all 256 and 4,096 prefixes against the complete independent QuSpin frames.
There are 2,758 supported isolated prefixes and two complete-space spans.
Maximum independent cross-prefix leakage among supported isolated prefixes
is `3.18e-9`, below the unchanged `1e-7` requirement. The four-state estimates
are `4.57e-15` and `8.70e-14`. Cross-prefix overlap sums use positive squared
entries instead of subtracting nearly equal projector traces.

The original eight high-energy cluster discrepancies remain unresolved. Four
small-gap boundaries shared by those cluster pairs do not acquire precision
support. Supporting a containing prefix does not improve an individual
direction or replace any original cluster cut. All 128 original numerical
files remain unchanged; original catalogues reproduce exactly, and the study
reopens with ED, Hamiltonian compilation and array loading disabled.

Evidence is retained under external work key `numerical-ed-release-_jba1xca`:
`complete-prefix-precision-assessment-v2` and its driver,
`complete-prefix-consumers-v2.log`, and the ordinary development-gate log.
The initial v1 assessment remains as a narrower predecessor that did not
claim the two complete-space spans. Shared consumers cover public planning,
restored execution, observations, size comparisons, C collections and blind
history. This increment does not close general numerical release.

Final qualification passes 169 affected Python controls, five selected actual
DSH composition controls and ordinary G0/G1. The eleven other composition
cases are outside this selection, not dependency skips. The actual host tests
cover restored persistent jobs, review wake-ups, complete/partial sector joins,
frozen comparison and numerical continuation. Source and legacy byte checks
are retained beside the v2 assessment.
