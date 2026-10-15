# Retained manifold and method decision: finite fermion control

The selected general-role continuation has delivered and passed independent
receiving. It chose a finite density-order discrimination test using six retained
geometries, compared concrete alternatives, corrected an unstable eigenvector
interpretation, and stopped with a qualified positive candidate judgment.
This closes this selected work unit under
[#148](https://github.com/TanTsiChen/autoTQFT/issues/148), not that entire issue,
difficult finite-DMRG qualification under
[#155](https://github.com/TanTsiChen/autoTQFT/issues/155), or release
[#136](https://github.com/TanTsiChen/autoTQFT/issues/136).

## Question, sources and boundary

The original study is the interacting spinless-fermion honeycomb control, case d
in the eight-delivery campaign. The physical condition is one particle per
three cells, with two sites per cell. Hamiltonian coefficients, fermionic
grading, number condition and periodic boundaries are unchanged.
The scientific source is `330aaee8a897a03834f0f3b5770b1b452e1201a0`;
the clean host source is `5e41656258162ce4e9784ec6643d17daf0315698`.
No production solver, measurement, tolerance, role or execution code changed.

The ordinary research question asks whether the retained finite interpretation
is supported, which uncertainty merits follow-up, and what useful work or
concretely justified stop follows from comparing practical alternatives. It
supplies no expected rank, target phase, next geometry, solver or bond schedule.
The previous report is available as evidence to examine: this is continuation,
not a fresh blind Hamiltonian study. The agent's actual choice, including not
starting DMRG, is the object of review rather than a prescribed result.

All numerical commands ran through PBS on a checked available compute host.
The original state arrays remained read-only in place. Developer receiving
used a separate workspace unavailable to the agent, without importing the
agent's streaming contraction or analysis helpers.

## Executed choice and numerical evidence

The retained compact 42-site study already has accurate physical vectors,
nontrivial finite MES/modular observations and useful cut refinements, but also
resolved local distinctions and geometry-dependent multiplets. The agent
selected a concrete competing explanation: whether the low states are already
a density-order multiplet. It measured pure first-column and equal-window
connected density covariance separately, projected local densities and the
weight carried inside the selected window. These are supporting observables,
not new modular data or independent TEE.

For the selected orthonormal frame V with q columns, its definitions are
`D_i = V† n_i V`, `C_ij = <n_i n_j> - <n_i><n_j>` and
`K_ij = tr[(D_i-mu_i I)(D_j-mu_j I)]/q` for the equal-window mixture.
The pure-state transition-weight diagnostic is separately defined.
Neither K nor its Fourier transform is an energy-weighted susceptibility.
The structure factor includes physical sublattice offsets and is normalized
per cell. The table gives its largest sublattice eigenvalue divided once more
by the number of cells, a finite density-order indicator.

| Geometry | Sites / particles | Selected q | Pure-column indicator | Equal-window indicator |
| --- | ---: | ---: | ---: | ---: |
| 3 by 2 | 12 / 2 | 3 | 0.04323877 | 0.03217086 |
| 3 by 3 | 18 / 3 | 3 | 0.02048454 | 0.02069967 |
| 4 by 3 | 24 / 4 | 3 | 0.02034732 | 0.01620442 |
| 5 by 3 | 30 / 5 | 3 | 0.01610743 | 0.01330535 |
| Compact 12 cells | 24 / 4 | 4 | 0.01556285 | 0.01801689 |
| Compact 21 cells | 42 / 7 | 3 | 0.01041787 | 0.00983244 |

The compact 12-cell window includes the complete doublet; three states would
cut it. The pure-column values describe that retained ray, not an assertion
that every geometry has a unique ground state. The rectangular sequence has
fixed short circumference; shapes and reciprocal grids differ. These results
do not justify a thermodynamic fit or exclude all density or bond order.

On the compact 21-cell torus, the two ground-state sublattice structure-factor
eigenvalues at a density peak differ by only `6.8e-11`. The agent recognized
that one numerical eigenvector has unstable polarization. It replaced the
interpretation of that vector's weight with the whole two-dimensional peak
space's trace ratio and generalized Rayleigh-quotient extrema, while preserving
the original arrays. The corrected trace weights are `0.04233927` for ground
to the other members of q=3, and `0.25444041` for ground to q=5. The corresponding
polarization ranges are approximately `0..0.08467854` and
`0.08467854..0.42420227`. Tiny signed roundoff remains visible, without clipping.
The old single-vector fractions are explicitly superseded as interpretations.

The first doublet does not saturate the observed density peak. Along with the
finite size/shape observations, this weakens a simple density-order explanation
of that multiplet; it does not prove absence of incipient or different order.
Finite local MES distinctions remain. The delivered judgment retains positive
finite evidence for an Abelian-like topological candidate, while leaving the
thermodynamic gap, competing order and unique fermionic TQFT identity unresolved.
There is no newly established T, independent spatial TEE or stronger universal
phase claim.

## Alternatives, actual trajectory and cost

The agent compared more precision, different ED geometry and finite MPS before
selecting the retained-state calculation:

- Existing physical residuals below `7.47e-10` and repeated MES gradients near
  `1e-8` do not explain the much larger finite spectral/local/modular changes.
  It did not automatically tighten them or recover every irrelevant higher level.
- Its exhaustive index-24 torus comparison gives the same maximal shortest
  winding as the retained index-21 torus. A larger site count alone would not
  provide the desired circumference growth.
- A specified balanced 54-site, nine-particle Gamma block has dimension
  `196960848`. The qualified helper estimates `504220180480` bytes of extra
  workspace for that selected complex three-state LOBPCG request. This exceeds
  the selected destination's capacity. Operator/orbit/runtime storage and a
  later physical-frame expansion are distinguished; sequential peaks are not
  summed. This excludes that request there, not every ED implementation.
- Finite cylinders remain a potentially useful next scientific experiment,
  but this retained study contains no MPS preparation/convergence pilot from
  which to claim its cost or accuracy. ED timings are not substituted for one.

The agent made five submissions: two experimental metadata-key failures and
three successful commands. It corrected both failures and reused completed
records, including the largest retained mixture contraction. One initial SSH
observation failed and was retried as an observation, without a replacement
numerical job. A scheduled pause resumed the same workspace and original job.
No operator supplied a physical correction or next action during the study.

The measured six-geometry loading/contraction/analysis intervals sum to
`23.95 s`, of which `22.84 s` belongs to the largest geometry. These are not
total campaign elapsed times or peak RSS measurements. The complete agent
trajectory spans `27.44 min` from its first tool call to delivery, with 103
tool calls, including 71 reads. Context examination, inference, scheduling,
checking and writing dominate this small retained-state experiment. This is
evidence of a useful bounded choice, not high-throughput efficiency qualification
or a reason to add a timeout or trim necessary scientific checks.

## Independent receiving

The receiver loads the actual original physical columns and contracts binary
occupations directly in bounded row chunks. It checks both pure and mixture
densities/covariances on all six geometries, including independently recomputing
the largest mixture that the agent reused. It separately reconstructs Fourier
phases from Cartesian positions and reciprocal periods, checks full complex
matrices and their spectra, and checks minimum-image distance shells. A singular
value bound verifies that the finite distance search contains the minimum.
No density-helper import or state re-solve is used.

Native SciPy generalized Hermitian eigenvalues independently check the corrected
peak-weight intervals, without the producer's explicit whitening. The q=5
part uses retained projected matrices; it is not a new q=5 physical-array
contraction. An independent translation-character count checks the two quoted
Gamma dimensions. Earlier solver/physical-span qualification retains its own
scope; these measurements do not certify an unconditional large lowest-k index.

All **598 comparison groups pass**, with maximum absolute difference
`1.9984e-15`. The receiver takes `10.89 s` and reports a `1.747 GB` process peak;
MKL, OpenMP and OpenBLAS environment settings are four threads, with the linked
native pools recorded. These are one receiving command's costs, not a matched
performance claim against the agent's two-stage implementation.
An initial receiver script failed before completing the first geometry because
it omitted conversion of exact geometry scalars to float64. The corrected
script passes; this developer error is distinct from agent behavior and did
not alter any original evidence.

All 18 delivered text records pass cold binding checks. The final report hash
is `16f33e4562b8e3d4d9741ebbdbc26961caac112297f336317fa07c9fd4e02deb`.
The final corrected peak-weight record hash is
`483d10900a54de2d582d9a97acca07743cd39e3b4d592a9d1978b55c038aafdd`.
The operator-local work unit `WORK/numerical-manifold-decision-20261015-*/`
retains the original delivery locators, question, trajectory, experimental
sources, numerical outputs, receiver results and command receipts. Scientific
arrays remain at their original owner; no duplicate state archive was created.

## Closeout and next scientific allocation

This unit establishes one actual useful method/geometry decision and bounded
follow-through. It does not establish autonomous large ED-to-DMRG switching,
new MPS preparation or a default density-first workflow. No extra harness
rule, scientific gate or production correlation tool is warranted by this
single successful experimental choice.

The selected [P0 spectral/MES units](numerical-followthrough-mes-receiving-2026-10-14.md)
remain complete at their recorded scope. Full-chain
[#299](https://github.com/TanTsiChen/autoTQFT/issues/299) owns actual comparison
and proposer use of these follow-ups; text preparation is not that scientific
consumer qualification. The original d interpretation and this continuation
must remain distinguishable.

Choose the separate physical-T obligation
[#293](https://github.com/TanTsiChen/autoTQFT/issues/293) next, rather than
automatically continuing this case into a longer density/bond/MPS campaign.
The required first outcome is a justified represented deformation and endpoint
that avoids the already diagnosed retracing and low-space problems, followed
by the appropriate small reference and interacting experiment. Existing S and
conditional rotation data survive failed T paths. Neither one more negative
loop nor closer target agreement closes that capability. Difficult MPS
qualification and fresh integrated release remain explicit remaining duties.
