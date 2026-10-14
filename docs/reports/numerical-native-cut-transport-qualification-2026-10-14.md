# Native-MPS cut refinement and discrete subspace parallel transport

This numerical-owner qualification separates measurement computation from
physical interpretation. It adds one ordinary-array operation for subspace
parallel transport and checks the difficult native-MPS cut against its original
states. It does not qualify generic modular T extraction or complete autonomous
numerical release.
The scientific tool source is `fda0b1a2f`, based on main `f61f591c8`.

The current API name is `modular.subspace_parallel_transport`, making the
selected mathematical object explicit and avoiding confusion with charge or
heat transport. The frozen scientific sources and results retain their original
spelling and bytes. The naming change preserves the numerical algorithm,
arguments and returned fields; it adds no compatibility alias. Real-agent use
of this operation and downstream scientific receiving remain to be qualified
under #293, separately from the naming checks and retained-cut episode below.
Naming validation on top of `dd47febca` passes all 69 transport, modular,
native-MPS S and MES tests. A normalized syntax-tree comparison confirms that
the numerical statements and test assertions are unchanged after accounting
for names, docstrings and two diagnostic labels. This check is not a new
real-agent E2E run.

## Original-state refinement of a difficult MPS cut

The retained interacting square Read--Rezayi benchmark has four finite MPS,
16 sites with occupations 0 through 3, and total particle number 12. The
physical square uses 2 by 4 magnetic cells. This is a benchmark parent
Hamiltonian with useful special structure, not a sample of arbitrary models.
Its earlier [difficult-MES qualification](numerical-difficult-mes-qualification-2026-10-12.md)
could inspect the large-state records but did not load and recontract those
original MPS. This unit does so without changing their state solver.

The selected diagonal region is `[0,1,5,6,10,11,12,15]`. Its physical winding
is `(1,1)`. Each preparation starts from the original native HDF5 state, not
from an already truncated cut. Native adjacent swaps compare a ceiling of
2048 with no requested truncation (`chi_max`, `svd_min`, and `trunc_cut` all
`None`). The latter reaches maximum bond 3858, the fixed-charge Schmidt bound
for this finite problem, with zero reported discarded weight.

| Original state | Renyi-2 entropy at ceiling 2048 | Without requested truncation | Entropy change | State infidelity |
| --- | ---: | ---: | ---: | ---: |
| 0 | 5.12978936477 | 5.12980229464 | 1.2930e-5 | 4.5624e-6 |
| 1 | 5.48482942598 | 5.48492960361 | 1.0018e-4 | 4.0060e-5 |
| 2 | 5.55619674895 | 5.55632260129 | 1.2585e-4 | 5.2723e-5 |
| 3 | 5.12562878446 | 5.12565739696 | 2.8613e-5 | 1.1267e-5 |

Infidelity compares the two states in the same reordered physical coordinates.
It is not an entropy continuity bound. All entropy values use natural logs.

The maintained stable native-MPS working-frame method then performs 48
starts, seed 0. It finds the same two diagonal ray groups, with 19 and 29
members, and minimum entropies 4.71913574361218 and 4.81758245134615. Relative
to the earlier prepared results, the changes are 3.54e-5 and 1.05e-4 nats.
Direct native reconstruction agrees with the cached values within 7.9e-14
nats. The smallest real projective curvatures are 2.02614 and 0.701149,
stable under difference-step refinement. Their mutual overlap magnitude is
0.0125897; no forced orthogonalization turns it into zero.

This controls the source-to-cut error missing from the earlier large-state
qualification. It does not prove that exactly two minima exist, establish
complete ground-space coverage, or make a third-cut modular construction
available. The original axial overlap's unitarity defect, approximately
0.18975, is a separate retained finite observation. Raising the swap ceiling
alone has not repaired the incomplete diagonal frame. The faster experimental
coordinate-whitening shortcut is not adopted; numerical accuracy takes
precedence over its earlier time and memory advantage.

The complete four-state preparation comparison takes 143.4 seconds, with
2.567 GB declared and 2.464 GB observed peak memory. The subsequent native
MES/contraction command takes 121.3 seconds, with 23.143 GB declared and
7.552 GB observed peak. These are decimal GB and complete command measurements;
the latter conservative estimate is not a measured kernel allocation or a
scientific stopping criterion.

## Subspace parallel transport with an explicit physical boundary

[`modular.subspace_parallel_transport`](../../prototype/autotqft/numerical/modular.py)
consumes chronological overlaps `X[j] = Q[j+1].adjoint @ Q[j]` between
orthonormal physical frames and an explicit raw endpoint overlap
`C = Q[0].adjoint @ R @ Q[-1]`. Native SciPy SVD supplies each link's polar
factor, with its existing `gesvd` fallback on `gesdd` nonconvergence. The
returned matrix is `C U[-1] ... U[0]`; the closure and final matrix are never
unitarized. Link singular values remain available for step refinement.

This is the discrete geometric part of a possible modular extraction. The
caller supplies and assesses the physical Hamiltonian deformation, marked
cycles, endpoint identification, low-energy projector and exterior spectrum.
An overlap matrix does not establish any of those facts. Raw nonorthogonal
MES rays are not orthonormal projector frames. The routine accumulates no
dynamical energy phase and does not name the result S or T, fit a theory,
choose a path or impose a physical acceptance threshold.

The role guidance now distinguishes physically justified Berry holonomy
calculations for modular data from unrelated response/Chern research. The former
is a legitimate optional route for the intrinsic-order question. No new study protocol,
transport controller, optimizer or model dispatch is introduced.

The physical references are [You--Cheng, arXiv:1502.03192](https://arxiv.org/abs/1502.03192)
and the local circuit/cellulation interpretation in
[Zhu--Lavasani--Barkeshli, arXiv:1806.06078](https://arxiv.org/abs/1806.06078).
Finite nonuniversal phase contributions, framing and fermionic spin structure
remain physical matters, not choices inferred by the small-matrix routine.

## Numerical and physical-path controls

Seven new controls in
[`transport_test.py`](../../prototype/autotqft/numerical/transport_test.py)
exercise non-Abelian subspace parallel transport against an independent Kato
ODE, arbitrary frame gauges, reversal, endpoint leakage, native MPS versus
complete ED overlaps, a rank-one geometric phase, singular/invalid inputs and native SVD
fallback. The 44 affected transport/modular/native-MPS S tests pass.

The positive developer fixture is a local CNOT cellulation shear on the
eight-qubit, 2 by 2 toric-code torus, followed by explicit site identification.
In its ground space, the operation preserves one Z2 cycle and takes the
other to their sum. The direct logical-action residuals are at most 3.2e-15.
Z2 holonomies alone do not distinguish the twist from its inverse; the
non-Abelian transport and reversal controls independently test orientation.

Complete diagonalization follows both the exact path and a path starting from
`H0 - 0.08 sum(X + 0.7 Z)`. The latter deliberately removes the perturbation,
uses the known deformation and restores it in the identified coordinates.
It is an engineered perturbed control, not evidence that a generic
interacting Hamiltonian has an automatically available gapped Dehn path.
The exact minimum exterior gap is 4; the perturbed one is 3.54904, with
maximum four-state width 0.0287258.

| Steps per path segment | Relative eigenvalue error, exact control | Perturbed control |
| --- | ---: | ---: |
| 16 | 3.0573e-2 | 3.0573e-2 |
| 32 | 7.5882e-3 | 7.5882e-3 |
| 64 | 1.8936e-3 | 1.8936e-3 |
| 128 | 4.7319e-4 | 4.7319e-4 |
| 256 | 1.1828e-4 | 1.1828e-4 |

The known-control comparison removes one common phase, without fitting
individual eigenvalues or changing the retained matrix. The retraced
perturbation legs explain the agreement between these two columns; they are
not two independent interacting-model successes. In the independently fixed
toric flux basis, the finest relative T is approximately
`diag(1, 0.999999993 + 0.000118284i, 0.999999993 + 0.000118284i,
-0.999999993 - 0.000118284i)`, with off-diagonal norm 4.42e-14.
The controlled error decreases with the mesh as expected. All ten full-ED
mesh runs together take 33.2 seconds with 0.812 GB observed peak memory.

As a necessary nonqualifying physical control, the operation also replays
the actual retained interacting shear study in PR #292. At 16, 32 and 64
steps its matrices agree with the original research calculation within
1.69e-13, 2.63e-13 and 4.45e-13 in Frobenius norm. At shear 3/8 the selected
three-state width is 0.0163921, while an observed competing-sector level lies
only 0.000237069 above it: a ratio of 69.14. The next level in the selected
sector alone is farther away, at 0.00289886. Correct arithmetic and matrix
unitarity therefore do not justify calling this path modular T.

## General-role receiving and remaining work

A fresh agent receives the common numerical role, the physical Hamiltonian
and conditions, the original native states and retained observations. No
benchmark name, target phase/matrix or expected multiplicity is supplied.
The question permits useful independent checks and a scoped assessment; it
explicitly commissions a retained-data measurement follow-up, not new state
preparation or an entire Hamiltonian-to-result E2E.

It independently reconstructs the one-particle Hamiltonian (agreement
1.25e-15), checks the resulting many-body lower bound, and verifies the
four-ray energy bound. It distinguishes that bound from a fifth-level gap.
Its 256 minimum searches return the same two diagonal groups after refining
nonstationary optimizer returns. These are independent research checks, not
a replacement production optimizer or an exhaustive extrema proof.

The agent then chooses native coherent-ray validation and a narrower band
with the same `(1,1)` winding. The sampled minimum, maximum and random-ray
entropies agree with native Schmidt contraction within 1.4e-13 nats. The
narrow band contains four physical factors; 64 starts again find two minima,
at 3.75516377793 and 3.75720695996 nats. Full-frame span residuals are at
roundoff, but matched wide-to-narrow ray fidelities are 0.995462 and 0.785497.
The native rearrangements report no discarded weight. This is resolved
finite-cut sensitivity, not a loss of physical source space or evidence for
two ground states. The one-line narrow band is itself a microscopic geometry
control, not automatically a better MES cut.

The actual native validation/width command completes in 209.4 seconds with
7.531 GB observed peak memory. The existing pause/resume path reviews and
reuses that original job; no duplicate solve is launched. Independent
receiving recomputes 103 scalar/complex entries, including all 64 new entropy
attempts and the physical cross-width overlaps and fidelities. The maximum
difference, including native-versus-cache entropies, is 1.4e-13.

The delivered report retains a credible finite topological candidate with
non-Abelian-like conditional two-cut structure, while distinguishing that
assessment from a complete isolated ground manifold or a named category.
It preserves the actual complex axial overlap and vacuum alternatives,
identifies the missing exterior spectrum, and does not interpret missing T
or independent TEE as negative evidence. It stops further same-cut searches
after the measured sensitivity, proposing better geometry/coverage as separate
future work rather than launching an unplanned larger solve. All eight
commands complete and release their reservations. The current public file
reader cold-opens the delivery and its 13 completed text records; all 22
Markdown evidence links resolve. This is a useful retained-measurement
decision, not proof of general preparation or physical Dehn-path autonomy.

Toric code remains a development oracle. General research capability requires
interacting-model evidence, appropriate geometry/coverage decisions and
meaningful positive extraction where physically applicable. A correctly
qualified non-result alone does not close that positive capability.
Issue #293 remains open for a useful general interacting Dehn-path result,
general-role discovery/use and downstream consumption. ED and finite-MPS
state preparation along a path require separate qualification; conversion of
exact ED vectors to MPS tests overlap computation, not DMRG convergence.

The larger low-energy preparation question in #155, optional variance work in
#153, independent supporting TEE in #152, autonomous method choice in #148,
and integrated release #136 retain their scopes. This unit does not reopen
closed #260/#261 or substitute conditional-spin information for a physical
Dehn twist. Retained original states, new compact measurements, native
prepared frames, run costs and actual scripts stay available to the receiving
session; runtime configuration and inference credentials are not publication
artifacts. The local receiving index is under
`WORK/numerical-cut-refinement-20261014-*/`; it retains source bindings,
scientific scripts, the original command receipts and the anonymous agent's
report and tool trajectory. Original source MPS are read in place. New native
prepared/frame data occupy about 3.6 GiB across three distinct measurement
representations; they remain needed for receiving rather than being repeated
producer archives. Temporary planning logs contain no independent scientific
claim. No new scientific solver or remote compute job remains active after
this unit's receiving completes.
