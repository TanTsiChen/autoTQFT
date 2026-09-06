# Local SOS enrichment and charge-family certificate repair

Historical implementation and bounded experiment, 2026-09-05. Sources:
`5091b82c70a3cd298a10c83497cee9bf9d84673c` (bond/path and corner cones),
`f66fa88492635bbd86fd06e8ef7dc7baa392af82` (incident-bond star cones), and
`8278e78a0e83cc59805574df51d77b6062a3b2d3` (independent family repair and
refinement of retained certificates). The maintained scientific boundary is
the [SDP contract](../design/sdp-ground-energy-evidence-candidate.md).

The subject is the same four finite, fixed-number lattice tests as the
[structural audit](structured-sos-model-audit-2026-09-05.md). This experiment
implements stronger local cones, not just lossless symmetry reduction. It
does **not** establish the requested absolute total-energy accuracy of
`1e-4`, scalable accuracy at that tolerance, a thermodynamic result, or an
exact two-sided bracket. Numerical ED/DMRG estimates are comparison evidence,
not inputs to SOS and not certified upper bounds.

## Implemented mathematical changes

All new levels retain their declared baseline and its number localizers.
Zero extension of every old Gram certificate proves inclusion without
depending on numerical solver monotonicity. The exact Hamiltonian, including
finite-torus multiplicities, fluxes, coefficients and particle sector, is
unchanged. New levels remain explicit choices; unsuccessful experiments do
not replace a cheaper or better incumbent by default.

- Bond cones add `{a_i,Z_j a_i,a_j,Z_i a_j}` and its adjoint as separate
  four-word charge blocks on every nonzero physical hopping edge. They
  couple hopping coherence to the two-site occupation probabilities.
- Path cones include every pair at hopping-graph distance at most two.
  They still do not couple different pairs in a single Gram matrix.
- Star cones retain the whole path level and couple all bonds incident to
  each center j: `{a_j} union {a_i,Z_j a_i,Z_i a_j : i adjacent to j}` and
  its adjoint. A degree-d center has `1+3d` words per charge and a diagonal
  square sum `(1+3d) I`. The new cross-entries include conditional
  three-site correlations. Degree-zero centers add nothing; degree-one
  stars are exact duplicates of existing bond cones and are omitted.
- Heisenberg corners retain the complete old triangle-augmented basis and
  add complete three-spin cones on every open two-bond wedge, excluding
  already represented triangles. On 3x3 this is 36 triples, each split into
  charges of dimensions `1,6,15,20,15,6,1`.

At fixed physical hopping degree, the additional star cone dimensions are
bounded and their count is O(n). The retained occupation-pair baseline has
O(n^2) small cones, and global linear blocks still grow with n. This is a
polynomial structural scaling statement, not a measured large-system
runtime or fixed-precision guarantee. Neither a complete sector basis,
global quadratic D/Q/G cone nor full-system cluster is used. On a small
diameter-two torus the path level includes every pair, but they remain
independent two-site cones.

| Model and scope | Structure actually used | New star/corner blocks before translation |
|---|---|---|
| Honeycomb hard-core boson 3x2, N=3 | Exact hard-core algebra, U(1), six translations, complex moments, physical hopping graph | 12 stars, two 31-word charge blocks each |
| Checkerboard hard-core boson 4x2, N=2 | Exact hard-core algebra, U(1), eight translations, complex moments, finite V1=8 retained | 16 stars, two 28-word charge blocks each |
| Honeycomb spinless fermion 3x2, N=2 | CAR with full JW strings and signed mode translations, U(1), six translations | 12 stars, two 31-word charge blocks each |
| Heisenberg 3x3, N=4 | U(1), nine translations, real Gram, exact SU(2) audit for model/sector justification | 36 local triples, seven charge blocks each |

U(1) does not discard charged operators: a charged Q still produces a
number-conserving `Q^dagger Q`. JW strings describe the fermionic algebra,
not the physical cluster diameter. No free-particle, frustration-free,
nearest-neighbor-exclusion or unverified point-group assumption is used.
The odd anisotropic Heisenberg torus is frustrated. Its SU(2) symmetry is
not a claim of a full SU(2) irrep SDP implementation, nor permission to
impose SU(2)-averaged expectations on an arbitrary fixed-Sz state.

## Focused correctness controls

The model suite checks each physical hopping graph against the independent
contract edge tables; all local blocks close under the exact translations,
including CAR signs. An eight-site ring has eight bond pairs and sixteen
distance-two pairs, not all twenty-eight pairs; its star blocks stay at
seven words per charge. Invalid endpoints, algebra selectors and unsupported
higher-body Hamiltonian terms fail closed.

The numerical suite checks reduced/unreduced agreement on small controls,
exact certificate zero extension, independent projection of overlapping
charge families, full PSD/identity replay, the actual CLI level routing,
and solver-failure observation. A failed progress callback leaves scientific
certificate bytes unchanged.

Strict improvement is established on controls, not presumed on actual tests:

| Control, fixed N | Weaker numerical optimum | Stronger numerical optimum | Numerical ED |
|---|---:|---:|---:|
| Four-site hard-core ring, t=1, V=2, N=2: bond -> path | about -4 | about -2 | -2 |
| Six-site hard-core ring, t=1, V=2, N=3: path -> star | about -4 | about -3 | -2.605551275464 |

Both stronger controls produced exact lower certificates. The six-site
control explicitly retains a nonzero ED gap; it tests the additional star
cross-entries without making a full-sector solve the SOS algorithm.

## Matched local-level benchmark

Run root basename: `sos-local-5091b82c-20260905`. Frozen source matches its
name. Each level was a separate sequential process with its own fresh output
directory. SCS used 50,000 iterations, one thread and denominator limit
1e9. Particle levels used tolerance 1e-8 and a 180-second per-unit CPU stop;
Heisenberg used real Gram, tolerance 1e-7 and a 480-second stop. All eleven
units completed and their repaired certificates passed exact replay.

The particle baseline below is the occupation-pair level (CAR version for
fermions), not the full quadratic extension. Honeycomb's ordinary 12-site
default is the cheaper charge-weight-one level; the explicit pair baseline
is selected here to isolate local additions.

| Model | Level | Numerical objective | Certified lower bound | Solver / level seconds |
|---|---|---:|---:|---:|
| Honeycomb boson | occupation pairs | -7.193246834162 | -7.193247695798 | 0.148 / 11.149 |
| Honeycomb boson | bond | -7.193246637936 | -7.193249442229 | 9.981 / 30.554 |
| Honeycomb boson | path | -7.193246863022 | -7.193249448828 | 6.793 / 28.336 |
| Checkerboard | occupation pairs | -4.168042907263 | -4.168058426789 | 0.145 / 8.580 |
| Checkerboard | bond | -4.168043049370 | -4.168050656898 | 0.651 / 14.547 |
| Checkerboard | path | -4.168043135230 | -4.168379592197 | 1.506 / 19.798 |
| Honeycomb fermion | CAR occupation pairs | -4.795497892042 | -4.795499191344 | 0.145 / 12.764 |
| Honeycomb fermion | CAR bond | -4.795498012125 | -4.795504378515 | 6.045 / 28.306 |
| Honeycomb fermion | CAR path | -4.795498005298 | -4.795502558955 | 3.059 / 25.443 |
| Heisenberg | triangle baseline | -3.412815019900 | -3.413110184524 | 184.857 / 327.645 |
| Heisenberg | triangle + corners | -3.412814704659 | -3.413170152729 | 99.420 / 307.735 |

All solver statuses were `optimal`, which is numerical, not a certificate
of SDP optimality. These additions did not materially improve the numerical
objectives on these four actual models. Small differences between exact
certificates arise from numerical projection and PSD repair; a newer,
weaker certificate is not substituted for a better incumbent. In particular,
the Heisenberg improvement over its earlier looser-tolerance run must not be
attributed to adding corners: the matched baseline improves too.

## Star benchmark and the repair defect it exposed

Run root basename: `sos-star-f66fa884-20260905`. Settings were SCS, one
thread, tolerance 1e-8, 50,000 iterations, denominator limit 1e9, and a
300-second CPU stop per model. All three finished and retained exact
certificates, but all numerical solves reached the iteration limit with
status `optimal_inaccurate`. Their objectives must not be reported as
certified bounds or established relaxation optima.

| Model | Numerical objective | Original common-shift certificate | Repair loss | Solver / level seconds |
|---|---:|---:|---:|---:|
| Honeycomb boson | -7.192116250741 | -7.195923008950 | 0.003806757950 | 171.183 / 283.821 |
| Checkerboard | -4.161596151262 | -5.250879221271 | 1.089283070271 | 147.813 / 219.337 |
| Honeycomb fermion | -4.788605799593 | -4.792603098700 | 0.003997298700 | 168.375 / 282.627 |

The original repair used the worst PSD defect to choose a common diagonal
shift for **all** charge blocks. This is sound but unnecessarily weak when
many independent local families are present. The checkerboard certificate
exposes the effect particularly clearly. It is not evidence that adding
valid constraints lowers the true relaxation optimum.

The fix in `8278e78a` expands every charge-complete family's diagonal squares
exactly, verifies a positive scalar identity, and pays only that family's
shift. A charged block by itself is never assumed to have a scalar diagonal
sum. The cap is explicit per family, with total iterations separately
recorded. Tests insert one defective star and check that unrelated matrices
remain byte-for-byte unchanged and the exact price is seven times the
shift, not the scalar sum of the whole problem.

The new refinement API first replays a complete incumbent. It subtracts a
declared common diagonal shift, increasing L by the exact corresponding
scalar, then repairs each family independently and replays the entire new
certificate. An unphysical search target cannot bypass PSD or identity
checks, and a weaker candidate cannot replace the valid input certificate.
Tests recover deliberately over-repaired certificates exactly, reject
tampered inputs, preserve the incumbent for an excessive target, and prove
observer failure does not change output bytes. This changes only the
certificate construction, not the problem or its relaxation optimum.

## Refinement without another SDP solve

Run root basename: `sos-refine-8278e78a-20260905`. Each of the three complete
star certificates above was reopened, hash/binding checked and fully
replayed as input. The search target was its own numerical objective rounded
to nine decimal places, **not** an ED/DMRG energy. The exact API used
denominator limit 1e9 and repair cap 60 per family, in one sequential thread
with a 180-second CPU stop per unit. All three completed. No SDP solve or
partial state was resumed, and the original problem bytes are identical.

| Model | Refined certified lower bound | Remaining repair loss from target | Refinement seconds |
|---|---:|---:|---:|
| Honeycomb boson | -7.193771911873 | 0.001655660873 | 88.823 |
| Checkerboard | -4.563111865937 | 0.401515714937 | 48.696 |
| Honeycomb fermion | -4.790281796982 | 0.001675996982 | 92.092 |

All improve their input star certificates; only the fermion result beats
the previously available best certificate across levels. The refinement
counts of 146, 218 and 146 are **total** iterations over many independent
families, not violations of the per-family cap of 60.

The original common shift was unnecessarily expensive, but family repair
does not remove affine-projection errors or solve an ill-conditioned SDP.
In particular the checkerboard star certificate remains much worse than
its occupation-pair/bond incumbent. It is retained as diagnostic evidence,
not selected as the best result.

The existing document writer retained three new problem/certificate/receipt
sets under `<model>/<original-level>/`. Their paths, IDs, SHA-256 hashes,
exact targets and refinement diagnostics are in `run.log`; that log's
SHA-256 is `fe743c88f255d2c457801c9a7d04a874c44d05551934df5f8e7af3682d3c8b28`.
All nine documents were reopened and checked against these hashes, the
unchanged source problems, H, scope, certificate identity and exact receipts.
This additional reopening is a persistence check, not a second independent
implementation. The final certificate file SHA-256 values are:

| Model | Certificate SHA-256 |
|---|---|
| Honeycomb boson | `5a054b45ade9432ea89f03a556d61eacc51ba79e1ad00831f838e1149f2a98f0` |
| Checkerboard | `89a8cd44b03fc4a0dca7e9b7b33a556c2645794ebabd7c9de503ac96171881b7` |
| Honeycomb fermion | `55e10669ebaecfb08350feaa48c27df3915a15e2d022b4b1f9f47709945845ae` |

## Best retained results and remaining accuracy gap

Select the strongest valid certificate across the declared levels, not the
latest one. The honeycomb boson best below is the previously completed
quadratic experiment already identified in the structural audit; it was
**not rerun**, and is not relabelled as a successful star result.

| Model | Best retained certified SOS | Numerical ED | Numerical DMRG | ED minus SOS |
|---|---:|---:|---:|---:|
| Heisenberg 3x3 | -3.413110184524 | -3.326233142218 | -3.326233142218 | 0.086877042306 |
| Honeycomb boson 3x2, preserved quadratic level | -7.182115370621 | -7.163805363423 | -7.163805363423 | 0.018310007198 |
| Checkerboard 4x2 | -4.168050656898 | -4.090177876380 | -4.090177876380 | 0.077872780518 |
| Honeycomb fermion 3x2, refined local star | -4.790281796982 | -4.780578463714 | -4.780578463714 | 0.009703333268 |

The fermion gap falls from 0.014920727630 for this experiment's CAR
occupation-pair baseline to 0.009703333268, approximately 35 percent. None
of the four total-energy differences meets `1e-4`.

The DMRG references are retained largest-chi estimates: chi 64 for
Heisenberg and 128 for the particle models. They were not rerun. Checkerboard
ED is the independent 120-dimensional N=2 reconstruction in the model
suite; its legacy comparison JSON has no ED entry. Legacy Heisenberg DMRG
has global scope, whereas the SOS has N=4: equality of the ground energies
uses exact SU(2) invariance and the minimal-|Sz| multiplet argument, not
identical scope labels or an emitted cross-scope artifact bracket.

The result distinguishes three limitations. First, some new positive cones
have no observable tightening effect at the tested numerical baseline
optima. Second, the star solves did not reach their numerical tolerances,
so the remaining star gaps cannot be identified wholly with the relaxation
gap. Third, even correct exact certificate repair can lose significant
energy when the numerical matrices require large affine corrections.
The implemented fixes address local correlations and repair overpayment;
they do not constitute a complete transfer of QMBCertify's ground-state
stationarity/positivity constraints or an SU(2)-irrep solver. Those need
their own correct proof roles and scope assumptions, as detailed in the
structural audit. No assertion is made that simply adding more local blocks
will achieve the target, or that the target is impossible for these tests.

## Evidence and validation boundary

The first two batches' fourteen comparison JSON files and all forty-two
retained problem/certificate/receipt files were reopened. Retained SHA-256,
Hamiltonian, sector, problem and certificate bindings, receipt status and
all exact-check fields agree. Reopening is a persistence/binding audit, not
algorithmic independence. The numerical proposer never has verification
authority; the unchanged exact PSD and full Pauli-identity verifier decides
each certificate.

The star comparison JSON SHA-256 values are:

| Model | SHA-256 |
|---|---|
| Honeycomb boson | `f87d010d3e43fb6d004a31e3fc719c165df5142e3edce6875506e57324c203d6` |
| Checkerboard | `823766ac31e6fcefcf365572cc7ccfa1319a279a2121a0217cfcd6f4cf5bdd0a` |
| Honeycomb fermion | `d7f4b308062412d1e24291f996f5437c12abf5cc4089957a0d1a407389124663` |

Focused validation passed: the full numerical-backend suite with Clarabel
and SCS, the model reconstruction/symmetry suite, the three structural
inventories, changed-file privacy and whitespace checks. No main-worktree
merge, push, full-system run, full-sector SOS fallback, or rewrite of older
evidence is part of this experiment.
