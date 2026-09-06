# Shared correlations and exact symmetry in the four SOS precision tests

Implementation commits: `dc43ecfd` (shared graph-supported correlations),
`4d93fa4f` (exact sparse multiplier encoding), and `98defd8c` (complete
Hermitian multiplicities of real momentum pairs).
Certificate-construction commit: `c453ac38` (exact per-charge fixed-N costs).
Shared density optimality commit: `d85e54c3`.
Sparse exact-residual evaluation commit: `8c2009fa`.
Scientific owner: [SDP evidence contract](../design/sdp-ground-energy-evidence-candidate.md).

This experiment targets absolute **total-energy** difference `1e-4` against
the retained ED/DMRG references on four fixed finite Hamiltonians and particle
sectors; reference values and their scope review are in the
[earlier local-enrichment comparison](local-sos-enrichment-2026-09-05.md).
A certified SOS lower bound and a numerical ED/DMRG estimate are not
a rigorously certified two-sided energy bracket. ED/DMRG states and energies
are never inputs to the SOS construction. No full-system RDM or occupation-
sector basis is constructed, and no fixed-degree precision guarantee at
larger sizes or fixed density follows from these tests.

## Mathematical changes

The connected-triple Heisenberg profile joins all weight-two words and all
words on every connected triple in one Gram block per U(1) charge. On 3x3
the complete selected span has 1,486 words, with charge dimensions
`42,162,333,412,333,162,42`. It contains the earlier 514-word triangle span and
every independent corner cone. The optional four-cycle extension has 2,215
words, selected from the exact interaction graph; implementation alone is not
a successful benchmark of that extension.

The shared-particle profile joins every quadratic D/Q/G word, occupation-pair
word and distance-two conditional hopping word by charge. Every old local
star span embeds. On the actual twelve-site hard-core graph it equals full
Pauli weight two (631 words), not the full operator algebra. The CAR version
keeps exact Jordan--Wigner strings. Old PSD blocks embed by word injection:
their congruence images add to a PSD Gram matrix in the new shared block.
This proves inclusion despite overlapping old words. Cross-entries of the
shared matrix are the actual strengthening, not just a relabelling of local
cones. At fixed graph degree the basis growth is polynomial, independently
of the chosen particle number.

Sparse multiplier encoding changes storage, not the relaxation. Every exact
nonzero coefficient, every multiplier and every coefficient equation remains.
The verifier regenerates the complete sparse rows; expanding them reproduces
the dense body exactly. Default dense problem bytes remain unchanged. Matched
small solves produce identical numerical Gram matrices and certified bounds.
On the actual twelve-mode CAR problem, compilation took 16.1 seconds with
sparse encoding versus 106.7 seconds in the first dense attempt. This is a
scoped timing observation, not an end-to-end precision or scaling theorem.

The real-momentum refinement replaces an unrestricted real matrix on each
nonreal `{k,-k}` pair by the realification of a complete Hermitian multiplicity
matrix. Its imaginary entries are retained. An exact integer packed map is
composed before Fourier coefficient cancellation. This enforces the full
translation commutant on each pair without changing the operator span,
particle sector, objective or coefficient row set. It is distinct from the
existing global continuous-SU(2) option: the Heisenberg precision run retains
its fixed-N U(1) sector rather than silently changing SDP scopes.

The fixed-N repair proves each charge block's diagonal sum exactly modulo
declared sector-annihilating equalities. A block shift pays only that block's
proved scalar cost and updates the corresponding equality multipliers with
the exact compensating signs. For the sixteen-site N=2 quadratic profile the
costs are `1,2,45,14,91`, rather than charging all 153 units for every block's
worst defect. Tests cover every N=0,...,4 for both hard-core and CAR bases,
isolated negative blocks, complete certificate/refinement replay, observer
failure, and rejection of diagonal sums that are not scalar on the sector.
This is a certificate repair optimization, not a stronger SDP or a full-sector
enumeration. Its runtime accuracy is measured separately from implementation.

The shared density optimality variants retain the entire ordinary
shared-particle span and add one D matrix on `{Z_i: all i}`, plus density and
hopping stationarity. This contains all prior two-density bond D matrices by
exact word injection, including their imaginary cross entries. The added
probe dimension is n, with no sector-state enumeration and no charged probe
that could connect a sector ground state to lower states in other sectors.
On the twelve-site honeycomb test this is 631 ordinary words and 12 D probes.
The added positivity is for all linear combinations of densities only, not
all possible ground-state probes. Tests cover exact PSD injection and D
expansion, number neutrality, boson/CAR reduced and unreduced solves, full
certificate replay, and explicit injected solver failure. Both native solver
regression paths still pass with this addition.

Exact residual evaluation now indexes all exact nonzero constraint
coefficients by Pauli word, instead of multiplying absent coefficients by
zero in every equation. This changes neither the residual nor its affine
correction. A matched six-site honeycomb N=2 proposal over the pentagonal
field, with shared density optimality and the same numerical solver output,
produced identical complete certificates, receipts and repair logs against
frozen `d85e54c3`. Observed end-to-end repair/replay times were 39.71 versus
36.86 seconds. This bounded probe is not a large-system speedup guarantee;
no real run in the table below consumed this later implementation.

## Qualification and small control

Focused checks cover exact injection of overlapping old certificates;
complete graph support and translation closure, including CAR signs; absence
of nonlocal triples on a larger rectangle; old/new reduced and unreduced
solves; exact PSD and polynomial replay; sparse nonzero deletion, duplication,
zero insertion and invalid index mutations; exact dense-body reconstruction;
realification and integer factorization with nonzero imaginary multiplicities;
and matched real-momentum controls at cyclic orders 3,4,6.
The numerical suite passes with both SCS and Clarabel. The exact SDP, model
reconstruction, energy-bound bridge, scientific-reference and structural
inventory suites pass. Privacy self-test and scoped scans pass. No broader
release or push gate is claimed.

A six-site hard-core ring with t=1,V=2,N=3 is a separate non-N=2 control.
With the 142-word shared-particle span, U(1), real Gram, translations, SCS
tolerance `1e-8`, 10,000 maximum iterations and denominator `1e8`, it returned
numerical objective `-2.6055512721200573` and certified lower bound
`-2.60556408308`, versus numerical ED `-2.6055512754639842`: difference about
`1.28076e-5`, in 8.27 seconds. The prior independent-star bound was about -3.
The same profile with Clarabel failed numerically; that failed probe is not
an accuracy result. The SCS control is now an empirical regression at `1e-4`,
not a proof that the level is complete for all six-site or fixed-density models.

## Frozen runs and resource boundaries

All real computations use persistent immutable worktrees, fresh external
output roots, an actual worker in a named tmux `compute` window, and one
read-only `progress` window per worker. They use one BLAS/solver thread and
an observed 8 GiB per-worker memory budget. Initially serial admission was
changed to at most two distinct model tasks only after checking headroom and
providing separate source checkouts/write roots. The natural yield point is
a complete model-level result. Resume never reuses partial solver iterations.

- `sos-shared-dc43ecfd-20260905`: dense CAR degree-two diagnostic, SCS `1e-9`,
  100,000 maximum iterations, 1,200-second CPU limit. This attempt was stopped
  explicitly when its iteration schedule would leave insufficient budget for
  exact replay. Its log remains; no certificate was accepted or resumed.
- `sos-sparse-particle-4d93fa4f-20260905`: sequential particle units from the
  frozen `4d93fa4f` snapshot, sparse encoding, SCS `1e-8`, denominator `1e9`,
  1,200-second CPU limit per unit. The fermion degree-two unit uses 30,000
  iterations, `3x2x2` signed CAR translations. The checkerboard degree-two unit
  uses 20,000 iterations and `4x2x2` qubit translations. A subsequent honeycomb
  hard-core shared-particle unit uses 20,000 iterations, `3x2x2` translations
  and a separately declared 1,800-second CPU budget.
- `sos-shared-spin-4d93fa4f-20260905`: connected Heisenberg triples, real Gram,
  nine translations, sparse encoding, SCS `1e-7`, 20,000 maximum iterations,
  denominator `1e9`. It ended by CPU-limit signal `xcpu` at the 1,200-second
  budget without a certificate. Its last printed iteration was 6,000. This
  is resource exhaustion, not an SDP optimum or a new lower bound.
- `sos-real-momentum-98defd8c-20260905`: the same connected-triple problem,
  additionally `--real-momentum-irreps`, SCS `1e-7`, 10,000 maximum iterations,
  denominator `1e9` and a 1,800-second CPU budget allowing for exact replay.
  It completed the numerical solve but exhausted that CPU budget during
  positivity repair, before producing any retained exact documents. The
  numerical objective `-3.33742053183` is a diagnostic, not a certified bound
  or established relaxation optimum. The exact Fourier map reduced native
  `nnz(A)` from 12,381,003 to 7,855,384; no original coefficient row was dropped.
- `sos-sector-repair-c453ac38-20260905`: the same quadratic checkerboard
  problem with U(1), eight translations, sparse encoding, SCS `1e-8`, 40,000
  maximum iterations, denominator `1e9` and per-charge sector repair. A fresh
  solve uses a 2,400-second CPU budget; no prior partial iterations resume.
- `sos-density-optimality-d85e54c3-20260905`: honeycomb hard-core 3x2, N=3,
  `sdp-u1-shared-particle-optimality`, six translations, sparse encoding,
  per-charge sector repair, SCS `1e-8`, 20,000 maximum iterations,
  denominator `1e9`, and a 2,400-second CPU budget. Its independent frozen
  checkout/write root permits admission alongside the checkerboard unit.

Terminal artifacts are `sos_dmrg_comparison_results.json` and the original-
coordinate exact problem/certificate/receipt under each unit's `exact/` root.
Each accepted value must pass full exact replay and payload hash reopening;
solver residuals and `optimal_inaccurate` status never certify a value.

## Retained results

| Model and scope | New certified SOS | Numerical ED/DMRG reference | Difference | Status |
|---|---:|---:|---:|---|
| Honeycomb spinless fermion 3x2, N=2 | -4.780593095405 | -4.780578463714 | 0.000014631691 | meets the comparison target |
| Checkerboard hard-core boson 4x2, N=2, sector repair | -4.090232500588 | -4.090177876380 | 0.000054624208 | meets the comparison target |
| Honeycomb hard-core boson 3x2, N=3 | -7.182115370621 | -7.163805363423 | 0.018310007198 | prior incumbent retained; misses target |
| Heisenberg 3x3, N=4 | -3.413110184524 | -3.326233142218 | 0.086877042306 | prior incumbent retained; misses target |

The fermion numerical objective is `-4.780578311740926`; SCS reached 30,000
iterations with `optimal_inaccurate`, but the repaired certificate passed
every exact PSD and full operator-identity check. Its level wall time was
576.49 seconds. All three retained payload hashes were reopened successfully.
Certificate SHA-256: `a03f14a7ac6e3794acce569d6e6b18485539a01bfdcbdf6cb0ccead18fb37367`.
Problem SHA-256: `1ec9d01dc9313797ff00f5453aefd4dae7274bbde9fce3b24aac5177840759ec`.

This fixed-degree method does not enumerate sector states, but N=2 is a
particularly favorable test for two-particle positivity. Its success must
not be extrapolated to a larger number of particles or fixed filling.
The older valid bound was `-4.790281796982`; the new certificate supersedes
that incumbent in the accuracy comparison, not in the immutable old artifacts.

The first checkerboard numerical objective was `-4.090201509134093` and its certified
lower bound improves the previous `-4.168050656898` by about 190 times in
reference difference. The level took 892.36 seconds; SCS reached 20,000
iterations with `optimal_inaccurate`, primal residual `1.4361e-6`, dual residual
`2.0347e-7`, native gap `8.9938e-7`. Complete exact PSD/operator replay succeeded
and all three payload hashes were reopened. Certificate SHA-256:
`b7c69e65b4e8b4be5908721aff268559d7469f2bbee8bfbfabcf7a52e3b085d3`.
Problem SHA-256:
`db2d64d6be9ae7942e4f94d14b71ff2f98ba30608e2352ed7dc8a2a9e4b98ce1`.
The numerical objective is within `2.3633e-5` of the reference, but affine
correction and positivity repair lose `3.8553e-4`. This suggests certificate
construction/convergence, not a demonstrated hierarchy obstruction, is the
immediate bottleneck for this unit. Solver status alone does not prove that
its relaxation optimum meets the target.

The `c453ac38` checkerboard follow-up reached the target with certified bound
`-4.090232500588`, reference difference `5.4624208e-5`, and numerical objective
`-4.090193267961858`. The ordinary quadratic basis still has 529 words. Its
**problem bytes are exactly identical** to the earlier degree-two unit above;
this was not a hierarchy increase. SCS reached 40,000 iterations with
`optimal_inaccurate`, primal residual `3.1699e-7`, dual residual `8.5374e-8`,
native gap `6.1388e-7`. Per-charge repair paid `3.9232588e-5` in total over
five blocks. The level took 1321.29 seconds (890.02 for numerical preparation
and solve, 382.80 for rounding/repair/full exact replay); the whole CLI unit
took 1327.99 seconds. Every PSD and all 6,617 operator-identity terms replayed,
and all three payload hashes and cross-document identifiers were reopened.
New certificate SHA-256:
`9305259fd275d9540876625bbe25e716129a4cc25361009e143d047e0df0bbd9`.
Receipt SHA-256:
`e408cf97f1d6bdddc745b020b2d5177d4f1437176366a5b375e1d0f74484c978`.
The worker exited zero and its read-only watcher was stopped. This proves
the target comparison is achievable at this already implemented quadratic
level for this model; it does not isolate the separate numerical contributions
of doubled iterations and improved repair without a matched ablation.

The honeycomb hard-core shared trial returned numerical objective
`-7.180658137404462`, certified lower bound `-7.198101748991`, and paid
`0.017443611991` in positivity repair. Its level
took 1120.92 seconds, reaching 20,000 SCS iterations with `optimal_inaccurate`,
primal residual `1.0528e-5`, dual residual `1.7314e-6`, native gap `2.0194e-6`.
Complete exact replay and all three reopened payload hashes passed.
Certificate SHA-256:
`94d2f00604c852e28704949c78c178350d95ed5cb276a434c3fa4cd333d5043d`.
Problem SHA-256:
`eedc33b8f448892e7719faa30ae0d86e27006562187c3cc6a35b84010c80f9f0`.
The old `-7.182115370621` remains the better certified incumbent. Basis
inclusion guarantees monotonicity of the mathematical relaxation optima, not
of incompletely converged, repaired numerical proposals. Even this trial's
numerical objective remains about `0.01685` below the reference; eliminating
certificate loss alone would not meet the target for that proposal.

The `d85e54c3` shared-density-optimality trial completed with numerical
objective `-7.1806539156306775`, but its certified bound `-7.183850091176`
also fails to improve the old incumbent. Its reference difference is
`0.020044727753`; the added density optimality did not produce a resolved
material numerical improvement over the ordinary shared trial. All six PSD
matrices and 2,949 operator-identity terms replayed. The problem contains
631 ordinary words and 12 number-preserving D probes. SCS reached 20,000
iterations with `optimal_inaccurate`, primal residual `3.9768e-6`, dual
residual `6.7971e-7`, native gap `2.7693e-7`. Five ordinary charge-block shifts
paid `0.003196175176`, after one repaired D multiplier. The level took
1727.66 seconds, including 626.68 for numerical preparation/solve and
980.2 for exact rounding/repair/replay; the CLI unit took 1733.83 seconds.
All three payload hashes and problem/certificate/receipt bindings reopened.
Problem SHA-256:
`3203f03fd0beff6273b1e64961bd67265be6c006fa5f4de3286c3a7188de3d6f`.
Certificate SHA-256:
`e8e16a11367036810c42a74eddf2e6dc623516cd9413fa4cc68ac04c2ede76bd`.
Receipt SHA-256:
`6b274777be5e65d5ed873a0ad21e11a9648c5f296851e4a684c5c7439c758ce4`.
The worker exited zero and its read-only watcher was stopped. This is a
completed non-improving trial of the selected improvement route,
not evidence that all ground-state optimality constraints or every truncated
hierarchy fail to meet the target.

Heisenberg still has no new accepted value from the connected-triple runs.
Its prior certified `-3.413110184524`, compared with `-3.326233142218`, remains
the incumbent. These are the same periodic anisotropic-coupling spin-half
Hamiltonian (Jx=1, Jy=2/3), not the square J1--J2 diagonal-bond model.
The 3x3 torus is frustrated by its odd periodic cycles. The fixed-N=4 test
uses U(1), nine translations and real conjugation reduction; equivalence of
its ground energy to the global reference uses SU(2) multiplet reasoning,
not a simultaneous fixed-Sz/SU(2)-averaged SDP scope.

## Outcome and remaining scope

Two of these four previously difficult comparisons now meet absolute total
energy `1e-4`: honeycomb spinless fermions and checkerboard hard-core bosons.
All reported best values have complete retained exact lower certificates;
ED/DMRG references were reused, not fed into SOS or represented as certified
upper bounds. The N=2 successes do not demonstrate fixed-density precision
at the same hierarchy level. No full-system RDM, full-sector endpoint,
assumed singlet or frustration-free substitution was used.

Honeycomb hard-core bosons still need a more effective truncated strengthening
than this density-probe choice, and better certificate conditioning. The
connected Heisenberg triples produced no retained certificate within the two
declared budgets: its computational bottleneck must be addressed before
asserting that the stronger level has passed or failed the accuracy target.
Neither remaining case is declared impossible. All real units in this report
are terminal and their read-only watchers are stopped; no worker is left
running for this experiment. Source snapshots, failed-attempt logs and
completed evidence remain intact. No push or release was performed.
