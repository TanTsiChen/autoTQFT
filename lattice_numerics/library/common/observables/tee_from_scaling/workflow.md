# Direct TEE from Scaling or Region Combinations

## Purpose

Extract topological entanglement entropy as an independent entanglement
measurement from multiple sizes/circumferences or a separately reviewed
Kitaev-Preskill or Levin-Wen region combination.

## Applicability

Inputs share compatible phase, state-selection, entropy, cut, and convention
contracts. A scaling fit contains enough distinct boundary measures to test the
area-law intercept and finite-size stability.

## Required artifacts

`entropy-scaling-series-v1` with measurements, uncertainties, geometry family,
and method/finite-size limitations.

## Produced artifacts

`tee-v1` with `evidence_kind` equal to `direct_scaling` or
`direct_region_combination`, fit model/range, \(\gamma\), uncertainty,
diagnostics, and `independent_measurement = true`.

## Algorithm stages

Fit the declared area-law model over reviewed ranges or evaluate the reviewed
region cancellation. Repeat under admissible fit ranges or region
perturbations, retain covariance and residuals, and separate statistical from
finite-size/systematic uncertainty.

## Numerical controls

Fit range, weighting, model order, uncertainty propagation, and stability
thresholds are declared before opening any topology oracle.

## Validation gates

Inputs are independent sizes or valid region combinations, units and entropy
definitions match, fit design is identifiable, residuals and sensitivity are
reported, and no single data point determines an untested intercept.

## Ambiguity and failure semantics

Insufficient sizes, unstable intercepts, or uncontrolled corrections yield
`AMBIGUOUS` or `UNRESOLVED`. One `4x4` system with two half-torus cuts is not a
direct TEE fit.

## Resource model

Compact post-processing over previously sealed entropy artifacts.

## Benchmark hook

Only the sealed direct estimate may be compared to a candidate value.

## Composition examples

Several compatible spatial-Renyi artifacts can be assembled into the required
scaling series.

## Implementation status

The workflow is `specification_only`.
