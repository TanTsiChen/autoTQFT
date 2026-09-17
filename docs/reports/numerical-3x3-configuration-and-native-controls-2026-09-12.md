# 3x3 configuration and native solver controls

The completed controls separate finite coverage evidence, Hamiltonian
representation and native solver behavior for the incomplete requests in the
[actual entanglement episode](numerical-entanglement-research-2026-09-12.md).
They justify further qualification of real-symmetric ARPACK. They do not yet
justify changing the adaptive default or accepting an incomplete request.

All calculations use the same perturbed 3x3 Hamiltonian, with dimension
262,144, float64 action and state arithmetic, four granted threads and a 6 GiB
planning allocation. Native parallel utilization is measured separately from
the grant; no assertion that all kernels saturate four cores is made. The
compute-side C stages finish and collect independently of an agent heartbeat.
No elapsed-time or memory estimate terminates a calculation.

## Configuration and finite coverage

Three fresh public plans use the actual LOBPCG experiment's seed 71634,
initial/minimum count eight, maximum count sixteen, 240 iterations and the
original `1e-10` residual and `1e-7` subspace requirements. They change only
representation and whether existing interval counts are disabled.

| Public case | Returned columns | Solver seconds | Four-state span error |
| --- | ---: | ---: | ---: |
| Auto, default counts | 8 | 229.31 | 4.17e-13 |
| Matrix-free, default counts | 8 | 252.17 | 4.27e-13 |
| Sparse, counts disabled | 8 | 247.61 | 4.17e-13 |

Auto selects CSR here. Auto and explicit sparse have byte-identical E/V arrays,
including with counts disabled. Matrix-free reproduces the original actual
p0006 arrays exactly. Counts therefore add finite coverage evidence rather
than changing the eigensystem. The enabled default is 262,144 sectors; this
input accounts for 65,536 characters. The counted four-state span has a
residual/separation estimate below `3.64e-12`. Sixteen-state expansions still
fail and the whole windows remain unresolved.

Independent assessment checks all 72 returned columns across these jobs and
their three 2x3 probes, with 29 original gap intervals. The 2x3 comparisons use
complete QuSpin spectra and spans. The 3x3 energies use the separate 32-state
reference; only the independently counted four-state band has finite index
coverage. Both study archives reopen, with 58 scientific files each unchanged.

## Same-input native kernels

Each native call requests sixteen states with the same seed and initial
orthonormal frame. ARPACK uses `which='SA'`, `tol=0`, `ncv=96` and 240 native
iterations. LOBPCG works with 32 columns, an absolute `5e-12` tolerance and 240
iterations. PRIMME MIN_TIME uses a 96-vector basis, maximum block eight, an
absolute `5e-12` convergence callback and 15,360 matrix-vector columns. None
uses a preconditioner. Native iteration and matrix-vector limits are different
units; these are explicit configurations, not equal-work claims.

| Native call | Retained columns | Maximum requested residual | Native seconds |
| --- | ---: | ---: | ---: |
| ARPACK, CSR | 16 | 1.46e-13 | 9.73 |
| ARPACK, matrix-free | 16 | 1.33e-13 | 21.93 |
| LOBPCG, CSR | 32 working | 4.19e-5 | 57.17 |
| LOBPCG, matrix-free | 32 working | 2.19e-2 | 61.59 |
| PRIMME, CSR | 2 converged | 1.32e-12 | 113.36 |
| PRIMME, matrix-free | 2 converged | 9.44e-13 | 262.12 |

The LOBPCG residual column concerns the prescribed first sixteen columns; its
larger working-frame residuals remain in the evidence. Independent action,
energy and span assessment checks all 100 retained columns. Both ARPACK calls
meet the original residual requirement and reproduce the independently counted
four-state span to `2.87e-13`. Other original request failures remain failures.
This is one native stage, not the complete adaptive sequence of independent
starts, expansion, coverage and recovery.

The six-stage C job takes 532.32 seconds and peaks at 2,144,501,760 bytes. Its
first external inspection is late, at approximately 57 seconds. A PRIMME
observer-format exception suppresses that version's callback events; action
progress and retained native histories remain available. The successor below
fixes the observer before its probes and large launch. No frozen driver is
patched during a run.

## PRIMME convergence and diagnostic output

Four further CSR calls isolate the native tolerance hint, default convergence
callback and hard locking. All retain sixteen diagnostic slots with
`return_unconverged=True`; the slots do not imply sixteen converged pairs.
Small success and injected-failure probes precede the actual C job. Arithmetic
callbacks check float64 and the native double-precision setting.

Changing the absolute hint to a norm-scaled relative hint while keeping the
same absolute convergence callback produces identical E/V arrays. It does not
explain or fix the incomplete request. Using native standard convergence also
leaves bad diagnostic states. Those three configurations have energy errors
below `8.04e-12`, but physical residuals reach about 3.8 and four-state span
error reaches one. Accurate-looking energies alone would wrongly accept them.

Hard locking improves the four-state span error to `2.86e-13`. Fifteen of its
sixteen columns meet the original absolute residual target; the remaining
column has residual `7.80e-12`, above `5e-12`. That request remains incomplete.
No target is weakened. Independent assessment covers all 64 diagnostic slots,
checks their normalization and recomputes their physical residuals; all sixteen
source files remain unchanged. The four-stage job takes 440.99 seconds and
peaks at 1,927,806,976 bytes.

PRIMME's pinned Python wrapper sets the native tolerance hint even with a
custom convergence test, and explicitly exposes unconverged diagnostics when
requested. Its ordinary `hist` energy and residual fields index native arrays
differently; this qualification does not treat them as matched eigenpair
evidence. See the [PRIMME 3.2.3 wrapper](https://github.com/primme/primme/blob/v3.2.3/Python/primme.pyx).
Physical residual checks and the native converged output boundary remain
necessary. No package-error claim follows from an unconverged diagnostic.

## Decision and retained scope

Keep the present qualified adaptive default and optional PRIMME boundary.
Next qualify a real-symmetric ARPACK option through the same requested-state,
degeneracy, precision, coverage and public execution checks, including the
original counterexamples and a broader input cohort. Do not infer a general
default from this one Hamiltonian. Complex Hermitian inputs need their own
qualified route: [SciPy documents that complex `eigsh` delegates to `eigs`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.eigsh.html).

Evidence is retained under external work key `numerical-ed-release-_jba1xca`:
`entanglement-configuration-v1`, `entanglement-configuration-assessment-v1`,
`entanglement-native-control-v1`, `entanglement-native-assessment-v1`,
`entanglement-primme-policy-v3` and `entanglement-primme-policy-assessment-v1`.
Their drivers, probes, failure probes, source/input bindings, original native
arrays, C requests, stage results and collections are retained. These controls
close the selected configuration/cost question; general numerical release,
broader modular measurements and autonomous research qualification remain open.
