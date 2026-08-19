# Finite-Size Scaling Workflow

## Purpose

Evaluate finite-size trends of a candidate torus ground multiplet without
forcing a thermodynamic intercept or choosing a fit because it matches a
candidate topological order.

## Applicability

Inputs belong to one parameter-hash and implementation-family campaign, use a
common boundary topology, and are partitioned into shape-compatible and
commensurability-compatible series. The primary size coordinate is the
shortest physical noncontractible cycle. `sqrt(N_cells)` is allowed only when
the model has no physical metric and is recorded as a fallback.

## Required artifacts

One `ed-size-campaign-v1` plus the validated `low-energy-spectrum-v1` and
`ground-space-v1` artifacts selected for the series. Each fitted point has an
excluded state, complete relevant-sector coverage, and uncertainty sufficient
to reconstruct the per-size metrics.

## Produced artifacts

One `finite-size-scaling-v1` containing every attempted fit family, accepted
and rejected fits, parameter counts, residuals, AICc or an equivalent
small-sample score, resampling, leave-one-out behavior, model spread,
shape-family modeling and sensitivity, direct spectrum/ground-space parent
identities for every point, and a calibrated extrapolation status.

## Algorithm stages

For sorted energies and candidate dimension `q`, consume the independently
validated definitions

\[
\delta_q=E_{q-1}-E_0,\qquad
g_q=E_q-E_{q-1},\qquad
G_q=E_q-E_0=\delta_q+g_q,
\]

and define `delta/g` only when `g > 0`. Fit splitting with both free-intercept
and zero-intercept exponential families when the point count permits, and
also test a reviewed power-law competitor. Fit the edge gap with the simplest
permitted constant-plus-exponential or inverse-length families. Derive the
thermodynamic ratio by joint resampling; if the gap interval contains zero,
the ratio remains unresolved.

One point supports only a per-size observation, two points support a trend,
three points permit only a low-confidence simple extrapolation, and four or
more comparable points are required before `QUANTITATIVE` is possible. Five or
more points make multi-model and leave-one-out evidence substantially more
credible but do not guarantee correctness.

## Numerical controls

Every fit family, parameter count, optimizer or linear-solve tolerance,
resampling seed policy, resample count, shape exclusion, and operational stop
is recorded. An accepted fit has fewer parameters than data points. A
fit must retain at least two residual degrees of freedom, so a three-parameter
exact interpolation of three points is rejected. Free and zero intercepts
remain separate hypotheses.

## Validation gates

All parent hashes and size identifiers match the campaign; size coordinates
are positive; confidence intervals are ordered; selected fits are accepted
candidates; each point binds direct spectrum and ground-space parents; no fit
mixes commensurability classes, and multiple shape families require an
explicit joint model; leave-one-out and model-spread results are retained even
when unfavorable.

## Ambiguity and failure semantics

Conflicting reasonable extrapolations produce `MODEL_DEPENDENT`. Too few
points, a denominator interval containing zero, incompatible shapes, missing
excluded-state evidence, or incomplete coverage produces `TREND_ONLY`,
`INSUFFICIENT_DATA`, or `UNRESOLVED`, never a finite-gap claim.

## Resource model

This is compact post-processing over sealed spectra. Bootstrap and model
enumeration scale with the number of size points and fit families, not Hilbert
dimension.

## Benchmark hook

A benchmark may compare sealed fit outputs but cannot select a candidate
dimension, fit family, intercept constraint, or excluded size.

## Composition examples

`ground_space_stability_series` consumes this artifact together with measured
symmetry fingerprints. The global ED diagnosis workflow uses the resulting
series before selecting any Modular route.

## Scientific source binding

Bravyi, Hastings, and Michalakis, arXiv:1001.0344v1, Theorem 1 and Section 2.2,
motivate exponentially narrow ground bands and local indistinguishability only
for geometrically local commuting-projector Hamiltonians satisfying TQO-1 and
TQO-2 under the theorem's perturbation hypotheses. Those results motivate fit
candidates and diagnostics here; they are not assumed for a generic input
model and never authorize forcing a zero intercept.

## Implementation status

The workflow and its common capability remain `specification_only`; no fit
engine is promoted.
