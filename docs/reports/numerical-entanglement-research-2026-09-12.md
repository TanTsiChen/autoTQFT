# Actual entanglement research and independent numerical assessment

An actual blind numerical role on frozen receiving source `fc4d8f54` completed
six experiments, eleven observations and two size comparisons. Its choices
separate optimizer, same-instance convergence and geometry questions, and its
analysis retains incomplete windows. Independent assessment checks every
returned energy and every measured objective. Eight high-energy reference
cluster comparisons remain unresolved at the original state tolerance.
General numerical release remains open.

## Physical question and exposure

The physical input is the noncommuting edge-spin Hamiltonian from the
[perturbed-entanglement controls](perturbed-entanglement-and-mes-direction-2026-09-12.md),
with star/face coefficients one and transverse fields `1/20` and `3/100`.
Only its normalized physical definition, allocation and an earlier frozen
blind pilot enter the role. Independent reference states, expected counts,
category data and comparison answers do not enter its task.

The pilot retained one iterative 2x2 frame and three Renyi-2 searches, each
with 48 starts. The new question asks the role to investigate cut dependence,
optimizer convergence and size/geometry evidence. The role uses
`gpt-6-astra` with effort `max`; its retained session lasts 2,643.15 seconds.
An inferred familiar Hamiltonian form remains prior knowledge, not measured
phase evidence.

Experiment preparation mistakenly inherited `count_max_sectors: 0` from the
algebra-count-disabled adversarial controls. The public product default is
262,144. This limits the present episode; it is not evidence that the product
lacks counting. A separate post-hoc check and fresh default-configuration
controls preserve the original task and all original outputs. The numerical
skill now distinguishes a disabled check from an attempted unresolved check.

## Actual experiments and execution

| Plan | Geometry / dimension | Algorithm and representation | Returned columns | C elapsed seconds | Sampled peak bytes |
|---|---|---|---:|---:|---:|
| p0001 | 2x2 / 256 | Complete dense Hermitian ED | 256 | 0.533 | 122,175,488 |
| p0002 | 2x3 / 4,096 | Adaptive LOBPCG, CSR | 16 | 6.174 | 198,754,304 |
| p0003 | 2x4 / 65,536 | Adaptive PRIMME, CSR | 16 | 24.107 | 577,306,624 |
| p0004 | 3x3 / 262,144 | Adaptive PRIMME, tensor action | 2 | 766.508 | 1,036,697,600 |
| p0005 | 2x3 / 4,096 | Complete dense Hermitian ED | 4,096 | 9.694 | 852,606,976 |
| p0006 | 3x3 / 262,144 | Adaptive LOBPCG, tensor action | 8 | 273.560 | 2,106,753,024 |

All six jobs finish operationally and are collected. The two small initial
jobs explicitly request two threads and 512 MiB/1 GiB; the remaining four
request four threads and 6 GiB. The two long tensor-action jobs reach sampled
peaks of 2.99 and 3.15 CPU cores. An allocation is not measured parallel use;
the short 2x3 job also retains one incomplete CPU sample.

There are eight actual review requests, all continuing the original jobs.
Initialization is inspected after 12.71 seconds on the long PRIMME job and
27.57 seconds on the long LOBPCG job. Their maximum uninspected computation
intervals are 133.40 and 77.32 seconds. Reviews discuss numerical action,
native residuals, expanded windows and memory, rather than liveness alone.
No review or budget estimate cancels a task.

Live reviews use bounded inspection tails. Complete progress pagination was
not achieved on the long PRIMME job: an arbitrary byte offset is refused.
The original native logs and final attempt records remain available. Two
other refused reads concern an unregistered resource and an absent diagnostic
key. The role corrects these requests and an arithmetic typo in its rationale;
neither changes frozen inputs. Transcript pruning retains a shortened revision
as well as the original complete tool result; these are not duplicate calls.

## Independent spectrum and measurement checks

The complete 2x2 and 2x3 QuSpin references come from the earlier qualification.
A new 2x4 reference diagonalizes every commuting translation sector with
standard Hermitian LAPACK and accounts for all 65,536 states and energies.
All sector projectors are checked for orthogonality, translation character,
Hamiltonian intertwining and full dimension. Real sectors use float64;
complex translation characters require complex128. The independent active
translation is the inverse of QuSpin's site-map gather convention. The
initial sign-convention failure is retained; the corrected 2x3 probe agrees
with the previous complete spectrum to `2.23e-14`.
[QuSpin documents the explicit symmetry/projector interface](https://quspin.github.io/QuSpin/generated/quspin.basis.spin_basis_general.html).

The complete 2x4 reference takes 1,320.08 seconds and peaks at 3,569,516,544
bytes. Every eigenvector is checked in its complete sector. Maximum residual
and sector orthogonality defects are `3.38e-13` and `9.40e-13`. Only low
reference columns needed for comparisons are subsequently lifted into the
full physical basis; the complete energy and validation denominator is kept.

For 3x3, two independent real-symmetric QuSpin/SciPy ARPACK requests return
32 states each. They agree in energies to `4.55e-13` and in the four-state
lowest span to `4.43e-13`. Maximum residual across both is `4.14e-13`.
Together they take 38.71 seconds and peak at 1,149,190,144 bytes. These are
sparse crosschecks, not complete perturbed-spectrum references or matched
cost comparisons with the adaptive jobs.

Separate exact external generator-rank and all-syndrome accounting gives
four states in the unperturbed lowest band and a gap of four. The exact
triangle bound on the 3x3 perturbation is `36/25`; Hermitian min-max therefore
retains exactly four eigenvalues in an isolated band with separation at least
`28/25`. This supports the lowest four-state comparison without establishing
higher perturbed indices. It is external qualification evidence, not a
constructor-specific live solver or a proposer instruction.

The actual assessment accounts for all 4,394 returned columns: 4,384 against
complete references and ten against the separately scoped sparse reference.
All ordered energies agree within the declared `2e-9` comparison tolerance.
All 4,363 available original gap intervals strictly contain the reference
gap; no extra interval slack is added. All 24 local-region cases and all
184 retained native MES objectives agree with independent QuSpin operator
and entropy calculations within `2e-10`. The local check spans the complete
one-/two-site Pauli algebra, including the off-diagonal witness and mean RDM.
The MES check evaluates every supplied coefficient vector; it does not prove
global minimization or basin completeness.

The complete 2x2 comparison has eight high-energy cluster discrepancies,
`1.82e-7` through `3.98e-7`, against the original `1e-7` state requirement.
Their adjacent separations are about `3.55e-9`; the unchanged reference
precision estimate is unresolved. Two standard LAPACK drivers on the same
represented production matrix also disagree at those cuts. The independent
and production matrix entries differ by at most `1.78e-15`, but equal-matrix
controls show assembly rounding alone does not explain the disagreement.
The original failures and cluster cuts remain. The four lowest 2x2 directions
and the other complete-reference request comparisons pass their state checks.

## Research outcome and remaining obligations

The role tests optimizer tolerance, independent starts, one-edge versus
cylinder cuts, local distinguishing witnesses, same-size complete ED and
growth along different geometry sequences. It preserves finite MES overlap
and shallow-minimum uncertainty. It does not promote the two-state PRIMME
return or the failed sixteen-state LOBPCG expansion to a complete window.
The original 3x3 public catalogue remains unresolved.

The two size analyses retain 37 original prefix joins and three missing
points. They perform no asymptotic fit and leave bulk gap and topological
GSD unset. Fixed width, both-direction growth and parity remain different
questions. A separate metadata-only count join checks the retained p0006
four-state span with estimated leakage `3.64e-12`; p0004 ends inside that
counted interval. This does not rewrite or retroactively improve the blind
analysis.

The next numerical decision requires same-input count, representation and
native-kernel controls. Wider low-energy requests, fine direction precision,
useful thicker-region TEE, physical modular paths and broader autonomous
research remain open. The present episode makes no S/T measurement.

Evidence is retained under external work key `numerical-ed-release-_jba1xca`:
`entanglement-research-v3`, `translation-reference-2x4-v2`,
`sparse-entanglement-reference-3x3-v1`, `entanglement-research-assessment-v2`,
`entanglement-small-dense-conditioning-v1`, `entanglement-retained-counts-v1`
and `entanglement-research-final-audit-v3`. All 128 numerical files reopen
unchanged with solvers, Hamiltonian compilation and array loading disabled.
Failed reference/probe/audit adapters remain alongside their successors.
