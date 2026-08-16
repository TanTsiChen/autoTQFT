# Minimum-Entangled-State Search

## Purpose

Find a complete, reproducible MES basis for one cut in an orthonormal numerical
ground space.

## Applicability

The ground-space dimension \(M\) and basis are validated, the cut is explicit,
and purity can be evaluated for arbitrary normalized coefficient vectors.

## Required artifacts

`ground-space-v1`, `cut-spec-v1`, and `purity-evaluator-v1`, including the exact
ground-basis order and parent hashes.

## Produced artifacts

`mes-basis-v1` with all \(M\) columns, purity/entropy, phase fixing, stable
ordering, complete per-restart seed and termination evidence, selected-restart
binding, deterministic reproduction errors, convergence, overlaps, and
stability checks.

## Algorithm stages

Find columns sequentially in the orthogonal complement of earlier columns by
maximizing purity, equivalently minimizing \(S_2=-\log P\). For \(M=2\), a
diagnostic parameterization is

\[
|\Psi(c,\varphi)\rangle=c|\xi_1\rangle+
\sqrt{1-c^2}e^{i\varphi}|\xi_2\rangle.
\]

Use every nonzero projected coefficient-basis seed and at least
`max(32, 8*M^2)` deterministic dense complex seeds. Complete every restart,
choose maximal converged purity, and tie-break by phase-fixed coefficient
sequence then restart index. Fix each column by its largest-magnitude
coefficient, lowest index on ties, made positive real. Stable-sort by entropy
then coefficients.

## Numerical controls

Use policy `deterministic_mes_multistart_v1` from
`lattice_numerics/library/common/conventions/numerical-policies.toml` unless a
newer reviewed workflow version selects another policy. Optimizer, gradient,
objective, seed-norm, phase, reproducibility, and overlap tolerances are search
controls. Seeds are independent of benchmark or candidate topology.

## Validation gates

All restarts have finite recorded diagnostics; selected columns converge,
reproduce from their stored seeds, are orthonormal, pass stationarity and local
curvature/neighborhood checks, and remain stable under the declared resolution
or restart extension. Direct and accelerated purity agree independently.

## Ambiguity and failure semantics

Multiple unstable bases, incomplete minima, nonreproducible restarts, or a
failed stationarity guard yields `AMBIGUOUS` or `UNRESOLVED`. Never retain only
the column nearest an expected anyon basis.

## Resource model

Purity tensors and restart grids remain HDF5 or scratch payloads. JSON records
compact selected coefficients and complete bounded restart diagnostics.

## Benchmark hook

After sealing, compare entropy sets and overlaps before coordinate vectors.
Ground-space `U(M)` changes make raw coordinates non-primary observables.

## Composition examples

Two or three cut-specific MES artifacts feed the corresponding Modular-S
workflow.

## Implementation status

The optimizer contract is `specification_only`.
