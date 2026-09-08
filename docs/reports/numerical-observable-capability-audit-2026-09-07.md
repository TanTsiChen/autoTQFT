# Numerical observables and the physical-model boundary

**Date:** 2026-09-07  
**Scope:** selected ED/DMRG source, package primitives and measurement design;
isolated source controls, with no eigensolve or MPS calculation

## Findings and design consequence

The reviewed routes need more explicit numerical requests and retained states,
but expose no missing universal field in the physical lattice contract.
Category predictions remain independent inputs to proposal and comparison.
The maintained [capability map](../design/lattice-contract-consumer-requirements.md#ed-dmrg-and-dynamics-capability-map)
now connects each measurement to its possible category/TQFT information,
method prerequisites and inference limits.

The immediate numerical handoff is usable states with physical basis maps,
followed by local observables and ordinary region entropies. TEE additionally
needs its own subtraction/scaling geometry and state/scale evidence. Modular
and transport routes have separate applicability conditions. This ordering
does not require S/T before TEE or turn a missing method into counterevidence.

## Inspected source and actual outputs

Both contributor branch tips were rechecked remotely and match the preceding
review. All inspection and probes used external source copies; contributor
branches and the active theory worktree were untouched.

| Source | Revision | Inspected behavior |
|---|---|---|
| `liangdonghu/autoTQFT:hu/lattice-numerics-architecture` | `7c6329ed45817c318da4cd6b2d04760374198028` | ED registry/worker, reconstruction/purity specifications, candidate-manifold handling and selected topology post-processors |
| `TanTsiChen/autoTQFT:xiao_update` | `956ebb0e8d8de92c768cc77672266b8925722469` | Toric-code solver and S consumer; general DMRG template |
| TeNPy 1.1.1 | `f08212bc972e0a08d123209288a0941379119963` | MPS entropies, regions, correlation length, momentum labels and finite-MPS TDVP |
| QuSpin 1.0.1 | `f0a5bf4adeb84a12855760059ee20078d2aa0d63` | Entropy/state dispatch and Hamiltonian solve, expectation and evolution interfaces |

Hu's [ED registry](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/library/ed/implementations/registry.toml)
retains specification-only general eigensolver, reconstruction and purity
entries. The [anonymous worker](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/harness/test/integration/planned_execution_summary.jl#L8)
does execute a selected binary density model. Its output dictionary at lines
73--87 retains energies and residuals, but not eigenvectors or their sorted
basis-state permutation. The preceding [worker conformance](lattice-ed-input-conformance-2026-09-07.md)
remains valid at its declared scope. That output alone cannot feed a generic
entropy, local-projection or MES consumer.

Hu's topology modules are useful post-processors, with different inputs from
a solver: `LocalIndistinguishability` takes already projected operator matrices,
`ModularQuality` takes already extracted matrices, and `TwistSubspaceTracking`
takes supplied bases and path samples. Their existence does not establish
Hamiltonian-to-observable execution. The newer
[candidate-manifold caller](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/harness/src/campaign/LowEnergyManifoldCandidates.jl#L82)
requires bound source-coverage evidence for eligibility; this is stricter than
the lower-level spectrum routine's defaults. Source bytes for the earlier
coverage, local-normalization and claim-aggregation findings remain unchanged.
Those [scoped findings](lattice-contract-ed-review-2026-09-04.md#findings-that-block-scientific-use-of-the-affected-code)
remain obligations for affected callers, not a new verdict about every path
in the fork. The full harness was not requalified here.

Xiao's [solver](https://github.com/TanTsiChen/autoTQFT/blob/956ebb0e8d8de92c768cc77672266b8925722469/lattice_numerics/dmrg/DMRG_toric_code/dmrg_toric_code.jl#L214)
retains normalized MPS states, recomputes physical H energies after penalty
optimization, records overlaps and bond dimensions, and reads states back
from HDF5. These are valuable inputs for later observables. It groups returned
states within a fixed energy window; neither that grouping nor energy-change
convergence establishes spectral completeness. The selected solver does not
compute an energy variance/global residual or a TEE estimate. Its local
qubit formula and numerical restrictions are a specific consumer profile.

The [S consumer](https://github.com/TanTsiChen/autoTQFT/blob/956ebb0e8d8de92c768cc77672266b8925722469/lattice_numerics/dmrg/DMRG_toric_code/dmrg_toric_code_calculateS.jl#L175)
builds coordinate-defined cuts with windings `(1,0)`, `(0,1)`, `(1,1)`,
orthonormalizes the supplied space using its Gram matrix, contracts a replica
SWAP kernel, and searches for low Renyi-2 entropy bases. It therefore offers
an existing MES route to examine, rather than requiring a lattice rotation
operator. Its output still needs state-coverage, cut-topology, optimization,
conditioning and convention review before scientific use.

Two limits are concrete. The source insists on exactly 76 symmetry-reduced
kernel entries per cut, which fixes its input dimension to four. It also
minimizes `-ln(Tr(rho_A^2))` for the three cuts; it does not calculate a
Kitaev-Preskill/Levin-Wen subtraction or a size-extrapolated TEE. Those results
must not be relabelled as von Neumann entropy or gamma. Renyi-2 may be selected
for another entropy study with its own prediction and applicability review.
No full MPS contraction, optimizer or modular result was reproduced here.
The quartet count is `(M^4+3*M^2)/4`: the identity fixes all quartets and each
of the three other replica/Hermitian index involutions fixes `M^2`. Thus the
four-state restriction follows from the count, not just the tested examples.

## Package primitives and the smallest adapter obligations

| Primitive | Source behavior | Required binding |
|---|---|---|
| QuSpin `hamiltonian.eigh/eigsh`, expectation and evolution | Complete dense or selected sparse eigenpairs; operator expectations and real/imaginary-time evolution | Spectral coverage, Hermiticity, residuals, state representation and probe operators; these methods do not infer a TQFT |
| QuSpin `basis.ent_entropy` | Defaults to `alpha=1`, natural logarithms and entropy divided by region site count | Use explicit physical sites and `density=False` for total entropy; keep entropy order explicit |
| QuSpin state dispatch | A square two-dimensional array defaults to a density matrix | A complete square eigenvector batch requires `enforce_pure=True` or per-vector calls; never infer state kind from shape alone |
| TeNPy MPS entropy | Bond entropy uses Schmidt weights; general segments use separate reduced-state contractions | Check that the requested physical region matches the bond/segment; include contraction cost |
| TeNPy correlation length | The older method has different units in higher dimensions; `correlation_length2` records the corrected convention | Bind transfer direction and physical length conversion; do not compare an MPS-index length directly with a physical region size |
| TeNPy `compute_K` | Assumes a suitable invariant cylinder state and fixes an overall phase through `expected_mean_k` | Use for its declared momentum-label convention; the imposed phase does not independently measure chiral response |
| TeNPy TDVP | Pinned engines support finite MPS; one-site evolution fixes bond dimension, while two-site evolution truncates | Choose evolution and time/bond/Krylov controls separately from ground-state DMRG; conserved energy alone does not bound evolution error |

The relevant primary interfaces are
[QuSpin Hamiltonian](https://quspin.github.io/QuSpin/generated/quspin.operators.hamiltonian.html),
[QuSpin entropy](https://quspin.github.io/QuSpin/generated/quspin.basis.spin_basis_general.html#quspin.basis.spin_basis_general.ent_entropy),
[pinned TeNPy MPS source](https://github.com/tenpy/tenpy/blob/f08212bc972e0a08d123209288a0941379119963/tenpy/networks/mps.py)
and [pinned TDVP source](https://github.com/tenpy/tenpy/blob/f08212bc972e0a08d123209288a0941379119963/tenpy/algorithms/tdvp.py).
No package installation or backend execution was performed. Package defaults
are adapter concerns, not new physical Hamiltonian fields.

## Small source controls

All controls use vectors/matrices of dimension at most five or an isolated
entropy arithmetic expression. They test conventions and source behavior,
not phases, variational convergence or numerical model spectra.

| Control | Actual source exercised | Observation and implication |
|---|---|---|
| Entropy weights `(3/4,1/4)` in a two-factor region | QuSpin `_ent_entropy` arithmetic branch, extracted through Python AST | Total von Neumann entropy `0.5623351446188083`; default density `0.28116757230940415`; total Renyi-2 `0.4700036292457356`. These are different quantities |
| Square pure-state collection | QuSpin's shape/`enforce_pure` branch expression | The default selects the mixed-state route; the explicit flag selects the pure-state route |
| Input state count M=1,...,5 | Xiao's actual quartet-enumeration loop, isolated from ITensors | Counts are `1,7,27,76,175`; the original `==76` guard only accepts M=4 |
| Exact toric-code and three-fermion S/twists | Hu `evaluate_modular_quality` | The default relation residuals are 0 and 2; supplying the appropriate projective relation gives 0 for both |
| Identical rank-one projector, endpoint basis phase `pi/3` | Hu `track_twist_path` | Raw coordinate transport has phase `-pi/3`; incorporating endpoint basis identification gives zero within `1.2e-16` |

The modular control uses the exact S and twists already derived in the
[target walkthrough](../design/examples/pointed-target-study.md). With
`Theta=diag(theta_a)`, the convention is `(S Theta)^3=xi S^2`, where xi is
the multiplicative central charge. The two targets have xi=+1 and -1.
Hu's [quality routine](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/harness/src/topology/ModularQuality.jl#L151)
allows an explicit modular-word target but defaults to `S^2`. Using that
default with bare three-fermion twists is a convention mismatch, not evidence
against the category or a lattice. No absolute framed-T lift was selected by
this control, and no matrix was adjusted to match an expected result.

The [transport routine](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/harness/src/topology/TwistSubspaceTracking.jl#L131)
has no physical endpoint-identification argument. The test uses
`B0=(1,0)^T`, `B1=exp(i*pi/3)*B0` and supplied gaps `(1,1)`.
Its returned coordinate map is `exp(-i*pi/3)`; multiplying by `B0^dagger B1`
closes this identity physical path. This explains the missing input rather
than treating an open-path coordinate map as an incorrect closed holonomy.

The QuSpin arithmetic/dispatch controls do not execute partial traces or the
package backend. The xiao control executes only the copied counting loop.
The two hu controls call the unmodified public module functions with Julia
stdlibs. The observed values can be reproduced from the named functions and
explicit inputs above. The fixed four-state guard is a consumer limitation,
not a legitimate requirement that a measured ground space have target rank.

## Measurement scope and staged continuation

The active map preserves early puncture/fusion, boundary/interface and
fixed-point algebra routes alongside entropy, modular and response methods.
It does not inherit the early assumptions that torus degeneracy is always
cheap, entanglement-spectrum counting uniquely identifies an edge theory, or
all F/R invariants have readily available lattice measurements. Known
constructor data can support conformance controls but does not independently
validate an arbitrary perturbation. S-derived N and D are dependent evidence.

Dynamics remains a concrete conditional branch. Real-space correlations and
spectra diagnose excitations, with selected statistics-dependent threshold
routes such as [Morampudi et al.](https://arxiv.org/abs/1608.05700). Controlled
preparation, fusion and transport can constrain braiding data, but require
operators, paths, state coverage, phase treatment and a separate protocol.
No arbitrary dynamical spectrum is assumed to identify a category.

The request now identifies retained states as pure eigenvectors, requests
total subsystem entropy, and explicitly leaves endpoint/framing/projective
modular conventions to be completed with the selected extraction method.
Physical model bytes and all interpreter code remain unchanged. An ordinary
two-factor entropy conformance case is specified in the
[consumer requirements](../design/lattice-contract-consumer-requirements.md#concrete-consumer-settings-and-retained-data).
Its purpose is to qualify state-to-observable transport before selecting
large-region subtraction and size scaling. Its result is not a TEE estimate.

Cost staging follows the actual method: state storage scales with the ambient
basis and retained-state count; a general reduced density matrix can be costly
even if a bond entropy is cheap; MES optimizations and four-layer contractions
can dominate their preceding state solve. Track construction, solving and
observation costs separately. DMRG/dynamics implementation is deferred, and
the physical-model contract acquires no production size bound or mandatory
symmetry requirement.

## Validation and artifact identities

The integration base is `1d981da247a8ed00876cfa0920d9d2fc7f56e026`.
The five isolated source controls above passed. The existing focused lattice
and target suites passed all 27 tests; the three structural inventory/policy
checks, local documentation links and generated-view checks also passed.
The export reopened the same two category records and repeated its two
256-column source-action comparisons. Target data, physical model bytes,
interpreter sources and earlier dated reports compare unchanged. No Hamiltonian
matrix was diagonalized, and no DMRG or time-evolution study ran.

The updated development request and regenerated study input have these hashes:

| Artifact | SHA-256 |
|---|---|
| `pointed-target-study-request.json` | `87bda97f0b4e87e4cdaa296bf0758a3b5886ab4f061074b97eb3ca305745087c` |
| `pointed-target-proposal-input.json` | `0086e5c4101e3d349ba1aaee0f0d5b74a557e5725fe25676b899e14c687e2f61` |
| Unchanged `toric-code-lattice-model.json` | `e8456dd0ab1c27e8699d69264c1e89e939860d15400fd302e06937720264547c` |

These are development examples, not released schemas or phase evidence.
