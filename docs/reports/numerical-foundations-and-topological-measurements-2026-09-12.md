# Numerical foundations and topological measurements, 2026-09-12

Implementation and qualification are in progress on the numerical geometry
branch. This report does not close the seven-item numerical development plan
or claim that the full-chain worktree has received these changes. Every
approximate physical array remains float64 or complex128. Exact charges,
symbolic matrix identities and product-basis indices remain exact.

The retained candidate-3 module/contract source manifest has SHA-256
`60ed1f066ad6283716566cd9cdace6e5ec055acfa5807525f43728368f52cdf1`.
Runs use fresh external roots. Earlier failed arrays and reports were not
rewritten. The controlled experiments explicitly allocate four CPU threads;
their elapsed times on a shared host are not normalized backend benchmarks.

## Lowest-k conditioning and reference precision

Native absolute stopping criteria previously admitted inaccurate directions
when the entire Hamiltonian was much smaller than the requested tolerance.
The native solve now changes small energy units while checking returned
physical pairs against the original Hamiltonian. Dominant scalar origins can
be subtracted in exact local tensor algebra before floating conversion. A
telescoping identity avoids an exponential expansion of local scalar parts.
Reported physical energies and residual histories retain their original units.
This does not change the eigensolver backend or manufacture index coverage.

The first centering candidate regressed on a large-bandwidth control whose
trace was comparable to the spectral width. Restoring small eigenvalues then
lost precision without a compensating reduction of the action scale. The
retained regression motivated a dominance check, and has its own unit test.

The same-input 104-case comparison against the previous 72 ordinary and 32
deliberate-fault cases found no lost previously correct subspaces, no newly
failed supported claims, and no loss of a previously passing whole request.
Ordinary strict whole-request comparisons improved from 66/72 to **68/72**.
The small-scale dimension-128 failure and one dimension-128 origin failure
were repaired. Two larger-origin and two fine-qutrit strict discrepancies
remain; they are not counted as successes. A separate 104-case fresh-seed
cohort also passes all supported-claim/recovery controls and 68/72 strict
ordinary whole requests. Its four raw discrepancies differ: a large-bandwidth
energy-scale input returns no qualified frame, a fine Ising pair disagrees in
individual directions, and two fine-qutrit cases remain. The Ising containing
two-state span passes while its individually compared reference directions
have unresolved precision. Equal aggregate counts do not imply identical
failure cases or prove fresh-seed nonregression against the older source.

Direct standard-library diagnostics on the two fine-qutrit inputs used real
symmetric SciPy ARPACK and Hermitian PRIMME in double precision. They reduced
the large existing direction error to the scale of disagreement among dense
floating references. These were different native allocations, not matched
complete adaptive-method comparisons, and justify no default replacement.
Tightening LOBPCG alone did not reliably fix those inputs.

The qualification assessor now reports the complete reference's own
residual/separation estimate. It preserves the original cluster cuts, strict
comparison and requested state tolerance. A reference that cannot support
the requested direction precision produces an unresolved reference assessment,
not a successful solver qualification. This distinction matters when gaps are
around 1e-13 and dense Hermitian drivers already disagree by roughly 1e-3 in
individual directions. A reference estimate is not a certified floating-point
enclosure. Stable containing subspaces and unresolved fine directions remain
separate obligations. Origin-independent coverage/gap work, refined references
and the complete-method comparison are still open.

## General finite spaces, sectors and selected states

`standard_local_space("spin", twice_spin=2*s)` emits the existing exact
LocalSpace definition, with descending magnetic quantum numbers and hbar=1.
The three previous aliases use the same construction. Exact commutators,
Casimirs and pi rotations were checked through s=15/2, including s=0. This
algebra test alone is not a large-dimension ED qualification.

`conserved_sectors` verifies explicit additive integer charges and product
gradings against the actual Hamiltonian's exact tensor commutator. It accounts
for every physical product index, builds ordinary sparse invariant blocks
from the already compiled local/JW action, and lifts states into the original
geometry ordering for measurements. It neither chooses a physical filling nor
treats one sector as global ground-state coverage. The caller uses existing
Hermitian libraries for diagonalization; no sector eigensolver was added.

Sixteen complete real/complex three-site controls cover the seven baseline
spaces plus spin-2. Every block action, the union spectrum and all 862 physical
eigenstate columns agree with independently assembled full matrices, including
degenerate eigenspace comparisons. Pairing conserves tested fermion parity
while particle-number restriction is refused. Joint spinful number sectors
account for all 64 states. A further **24/24 QuSpin controls** compare sector
blocks, every union eigenvalue/eigenspace, pure-state entropy and ordered
strings. They cover the seven baseline spaces plus general spins 2, 5/2, 3,
9/2 and 15/2, including real/complex hopping, up to dimension 1000 and 4,292
compared state columns. Maximum entropy disagreement is 1.20e-13 and maximum
projected-string disagreement 2.23e-16. The first probe exposed a reversed
general-spin coordinate adapter; checking each factor's native Sz diagonal
identified and repaired that benchmark mapping. Both attempts are retained.
This is independent Hamiltonian/JW/measurement construction, not independent
LAPACK implementation. Larger interacting sector costs and public sector ED
still require qualification.

The public numerical measurement tool accepts explicit orthonormal coefficient
columns in one retained prefix. Selected-state energy expectations and spreads
are labelled as properties of the retained Ritz operator. Measurements preserve
source residual and spectral evidence, without changing original arrays or
rediagonalizing the Hamiltonian. Tests cover coherent Bell-state entropy, covariance
under a complex degenerate-basis rotation and explicit recovery of parity
eigenstates from mixed-parity degenerate columns through the actual tool and
archive reader.

## TEE, MES and modular methods

TEE, MES and S/T are required deliverables. Contributor branches were fetched
and inspected. The hu common observable manifests mark the optimizer and
modular workflows as `specification_only`; its topology harness also contains
actual minima clustering, basis enumeration and modular consistency utilities.
The xiao toric-code DMRG S script contains replica-SWAP contractions, sequential
projected-gradient MES searches, phase fixing and three-cut interferometry.
Those observations do not qualify its numerical output or its model-specific
file workflow for adoption. No contributor source was copied into a live ED
owner.

The new common kernels implement:

- Finite Kitaev-Preskill and Levin-Wen entropy combinations on explicit disjoint
  regions. They retain the geometry and correlation-length obligations and
  leave thermodynamic gamma unset. The optional state-error allowance is
  conditional on a supplied trace-distance estimate.
- Renyi-2 MES searches with a q^4 purity tensor computed from physical Schmidt
  matrices. Standard SciPy BFGS uses the checked analytic gradient. Independent
  starts, direct contraction checks, tangent curvature, repeat discovery and
  Gram matrices are retained. Independent isolated minima can have finite
  overlap; they are not orthogonalized or rejected solely for that overlap.
  All independent candidate bases survive, with repeat-discovery evidence.
  A flat entanglement manifold is unresolved.
  Searches do not claim exhaustive global minima.
- Three-cut S interferometry, with oriented primitive cycles, their required
  sum relation, phase conventions and the Abelian-anchor assumption exposed.
  Tests include semion, Ising and four-sector modular data under independent
  phases, permutations and a common arbitrary frame rotation. These are
  algebraic method controls, not measured physical-model reproductions.
- Projection of a supplied microscopic mapping-class action, retaining leakage
  and phase information, and discrete forward non-Abelian parallel transport
  with an explicit endpoint identification. Tests check the spin Berry phase
  under path refinement, gauge covariance, nontrivial endpoint phases and
  rejection of singular links. This is not yet a measured generic Dehn twist.

TEE, MES, three-cut S and projection of an explicitly supplied microscopic S/T
action are connected to the existing public measurement operation. Three-cut S
reads prior MES measurement resources and binds each dependency. It supports
coefficient frames embedded in a larger retained source span. Physical circuits
use explicit local unitary matrices and factor permutations, including the same
graded regrouping as entropy and Hamiltonian conventions. Tests compare a
nonadjacent fermionic hopping gate with an independent full JW exponential,
check Fock permutation signs and refuse parity-odd/nonunitary gates. No phase
or polar correction is applied. Public adiabatic-path transport remains open;
an ordinary overlap does not automatically determine T.

The retained candidate-4 module/contract manifest is
`22b4b3a013b0bd7df87251c4dd2b0faf85cecd7bd64919c9eda12f7d44724689`.
Using previously qualified physical ED and QuSpin frames, **8/8** topological
measurement controls pass: seven encodings of the same toric order on 2x2,
plus spin-1/2 on 3x3 (dimension 262144). Each uses a complex rotation of the
retained ground frame, three physical cuts with 48 independent MES starts each,
direct QuSpin von Neumann/Renyi-2 entropy, explicit microscopic rotation/shear,
and the separately retained charge/flux labeling convention. Maximum entropy
disagreement is 2.02e-12; maximum S/T disagreement with that finite benchmark
convention is 3.78e-9. The 3x3 measurement/revalidation run took 3.07 seconds at
four allocated threads; this excludes the earlier ED solve and is not a backend
speed comparison. All raw searches precede opening the benchmark label reference.
No encoded toric helper enters live measurement code or scientific-agent input.

All eight contractible single-edge controls retain flat MES manifolds as
unresolved. Tiny plaquette subdivisions independently agree with QuSpin entropy
subtraction. The 2x2 KP value depends on the selected state and departs from
the larger-size plaquette value; the first pilot's assumption of a universal
ln(2) was rejected and retained. These regions do not qualify a thermodynamic
KP disk or LW thick annulus. In particular the tiny LW combination is not
silently assigned the toric thermodynamic gamma. Perturbations, thicker usable
regions, interacting noncommuting examples and genuine path/size convergence
remain required scientific experiments.

MES contraction and optimizer progress now expose real loop counts,
stationarity and elapsed times. A failed observation sink leaves the numerical
search unchanged; a native optimizer failure emits a failure event. The
numerical role skill exposes the current methods and their actual prerequisites,
without a target-dependent recipe.

Method references are [Kitaev-Preskill](https://arxiv.org/abs/hep-th/0510092),
[Levin-Wen](https://arxiv.org/abs/cond-mat/0510613), the
[MES construction](https://arxiv.org/abs/1111.2342), and
[three-cut interferometry](https://arxiv.org/abs/1412.0677). The implementations
retain their finite-size, state and convention requirements. General
parallel-transport methodology is also described in the appendix of
[Liu and Vanderbilt, Phys. Rev. B 92, 245138](https://link.aps.org/accepted/10.1103/PhysRevB.92.245138).

## Interacting fixed-number controls and compressed measurements

Five independently assembled QuSpin Haldane-model controls pass: hard-core
bosons on 2x2, 3x2 and 4x2, and spinless fermions on 3x2 and 3x3. Sector
dimensions are 28, 220, 1820, 66 and 816. Every sector eigenvalue/eigenspace is
compared, followed by same-state von Neumann and Renyi-2 entropy at each found
minimum on two cuts. The Hamiltonian, filling and periodic-bond multiplicities
follow the hu input and the [Zhu-Sheng-Haldane paper](https://arxiv.org/abs/1305.2255).
These sizes are smaller than the published principal systems; this is method
qualification, not a reproduction of their quoted modular matrices.

The first control exposed an exact-algebra failure: coalesced conjugate rational
phases could retain unresolved fractional powers of -1, even though the sum
was real. Normalizing the unresolved exact real/imaginary parts in the common
compiler fixes Hermiticity recognition. A regression covers several rational
phases; neither approximate Hermiticity nor a model-name exception is used.

The original strict-orthogonality MES filter incorrectly discarded independent
finite-size minima. The paper itself reports a small nonzero MES overlap.
An analytic span containing exactly the two product rays |00> and |++> supplies
a separate decisive control: both isolated entropy minima have overlap 1/2.
The revised search retains their original coefficients and Gram matrix. S
extraction marks a finite-overlap estimate and exposes inversion conditioning;
an ill-conditioned solve is unresolved, without matrix or basis repair.

Twenty searches (five inputs, two cuts, two independent seeds, 64 starts each)
retain all prior minima. One three-dimensional span has five minima on a cut;
all independent combinations remain as ambiguity. The 2x2 boson q=2 choice
cuts a degenerate spectral boundary and cannot establish a ground manifold.
The chosen q values are explicit benchmark spans, not adaptive phase decisions.

Direct suffix-charge counts also generate 496 two-particle coordinates on 32
fermion sites without allocating 2^32 indices. The shared measurement owner
now constructs Schmidt blocks directly from explicit physical indices using
their bipartite support graph and the same graded sign convention as full
tensors. It assumes no model family or charge label. Tests compare seven local
spaces, noncontiguous cuts, cached purity and analytic gradients with the full
coordinate calculation. A 32-site Slater determinant independently checks EE
and both finite entropy subtractions through its correlation matrix.

The five QuSpin inputs and twenty searches also pass through this compressed
path. Maximum entropy disagreement is 1.82e-12; maximum change from an original
minimum ray is 2.36e-8, below the declared 1e-6 state comparison. No full-space
lift is needed. The source manifest is
`71ca8739224edd6dc1385f81d879406b0c55e62b80a07521ab4b07ee830f98f9`.
Public sector ED/archive integration remains open; these coordinate kernels
do not implicitly change existing full-frame archive conventions.

A further adversarial check uses one stored product coordinate on sixty
spin factors. At a declared trace-distance bound of one, rounding `1-1/d` to
one for a large region previously discarded its entropy-error allowance.
The conditional continuity bound now saturates at `log(d)`. Both KP and LW
allowances are monotone and reach the sum of their weighted subsystem entropy
ranges. This fixes the uncertainty estimate; the measured product-state
entropy and the unset thermodynamic gamma do not change. All 27 affected
ordinary/topological measurement tests pass.

## Matched native methods through the final observation

Four controlled 3x3 torus runs use the same physical Hamiltonian, twelve
requested lowest pairs, two independent starts, seed, four-thread grant,
four-GiB allocation and physical tolerance 1e-9. Each includes the complete
adaptive procedure, coverage/count checks, archive write and reopen, and the
same 48-start MES measurement. Both standard native methods preserve the
independently qualified four-dimensional ground span. Every returned energy
agrees with the first twelve reference energies, and the incomplete excited
band is checked for containment, not misreported as its complete eigenspace.
Maximum energy disagreement is about 1.2e-11; all four final physical MES
comparisons pass, with maximum ray error 4.85e-10.

| Native method | Requested preconditioner | Adaptive solve, archive and MES (s) | Peak solve RSS (GiB) |
| --- | --- | ---: | ---: |
| SciPy LOBPCG | none | 17.59 | 1.42 |
| SciPy LOBPCG | auto | 17.65 | 1.42 |
| PRIMME | none | 11.67 | 1.16 |
| PRIMME | auto | 11.30 | 1.16 |

The auto preconditioner is unavailable under the declared reference-block
allocation on this input; these are effectively unpreconditioned runs.
Consequently this comparison does not measure an active preconditioner's
benefit. It supports PRIMME as a useful option for this workload, without
establishing a universal backend default. These are individual elapsed-time
observations on a shared host, not repeated normalized timing distributions.
The separate actual agent's two-thread jobs are not part of this matched
four-thread timing comparison.

The actual interacting three-state 3x3 request supplies a second matched
complete-method comparison at dimension 19683. Both methods use the agent's
8/8/18 initial/minimum/maximum allocation, the same seed and two-GiB solver
budget, and a four-thread process grant. The final observation includes the
three lowest energy states' von Neumann/Renyi-2 entropy and the spectrum of
their projected onsite colour operator, compared with the separate QuSpin
reference. Both return eighteen correct ordered pairs; all fully included
eigenspaces and the cut excited eigenspace pass their comparisons.

| Native method | Adaptive solve, archive and final observations (s) | Peak RSS (GiB) | H actions / total RHS columns |
| --- | ---: | ---: | ---: |
| SciPy LOBPCG | 63.78 | 0.55 | 1337 / 18081 |
| PRIMME | 103.67 | 0.48 | 2816 / 16645 |

Maximum state errors are 5.95e-9 and 8.16e-10 respectively; final entropy and
projected-operator disagreements are below 1e-13. Reference preconditioning
and exact counts remain unavailable on this non-Pauli input. Both retain
unresolved full-window complement checks at degree 400. LOBPCG uses up to
four action workers and PRIMME up to two within the same four-thread grant;
their different RHS block widths affect the useful action parallelism.
PRIMME processes fewer total RHS columns but makes more than twice as many
H calls, with action time 94.15 versus 52.03 seconds. This reverses the timing
order of the toric control and reinforces retaining both qualified options.
Generic action batching and repeated diagonal-product work are concrete next
cost targets. These observations do not justify reducing precision, relaxing
state checks, removing coverage diagnostics or adding model-name dispatch.
Broader repeated measurements and larger feasible dimensions remain open.

## Actual agent research and persistent execution

The qualified full snapshot has manifest SHA-256
`f4dfe93f2e144c7512cac2176d587125867dab29b232cf0fada07ae24a0768d9`.
Its 334 affected Python tests and ordinary G0/G1 pass. Those checks precede the
later rational-phase, direct-sector and compressed-measurement changes.

A scientific numerical role used the existing four-thread C pool. In the
continued study it explicitly selected two threads and four GiB per job.
Its first study computed three dense geometries and preserved a
larger-instance refusal caused by the operator's mistaken global dimension
cap. A successor retained that complete history and corrected the allocation.
It computed 2x3, 2x4 and 3x3 tori, including dimension 262144. All three jobs
were collected; larger actions used two action workers within the recorded
two-thread job grant. A provider WebSocket failure during analysis left every
computation intact. A fresh role restored the original task and research
context, completed three measurements and one size comparison, and froze its
analysis. All 62 original numerical files reopen unchanged; no ED was repeated.

The analysis distinguishes the counted q=4 finite intervals from incomplete
excited bands and global twelve-index coverage. It reports splitting/gap
uncertainty, nontrivial winding operators despite vanishing mixed-state
traces, selected local/open-string controls, all failed native attempts and
changed preconditioner choices. It makes no thermodynamic phase assignment:
two small squares and fixed-width growth are inadequate for a two-dimensional
limit. It also does not present inherited evidence as independent experiments.

The run exposed inefficient inspection of large native histories. The existing
`read` operation now accepts an explicit JSON key/index path, retaining the
original binding and complete selected-value pagination. No new tool or
scientific summary authority is introduced. Progress preserves compound random
seeds and small signed entropy rounding, instead of mislabelling these valid
diagnostics as invalid numeric fields.

A fresh target-blind role on the integrated receiving source also completes
an interacting complex-Hermitian three-state study. It starts from the
anonymous physical Hamiltonian, an adjustable coupling and a four-experiment
allocation, with no benchmark history. It chooses complete 2x2 and 2x3 pilots,
then the same adaptive method on 2x4 and 3x3. Dimensions are 81, 729, 6561 and
19683. The latter two expand from eight requested pairs to sixteen and
eighteen. All four jobs are collected; six local/product measurements and one
size analysis are frozen. Each job explicitly uses two threads; the larger
jobs use two GiB. The analysis retains all sixteen failed native attempts
before recovery, two corrected tool-request errors and unresolved complement
coverage. It examines off-diagonal projected local operators and a global
internal-symmetry string, distinguishes decreasing finite splitting from
exact GSD, and finds substantial local distinguishability of the observed
three-state span. It makes no thermodynamic or topological phase assignment.
These are two physical agent-study families, not a general autonomous
research qualification. No TEE/MES/S/T applicability was presumed on the
second input.

Independent developer-side controls assemble that Hamiltonian using QuSpin
spin-1 operators. Every Hamiltonian entry agrees at dimensions 81 and 729;
larger inputs use independent full-space action probes and retained state
checks. Complete spectra/eigenspaces are compared at 81 and 729;
larger references use all three explicitly verified global-cyclic sectors
and two independent native starts in each sector. Every returned ordered
energy and each complete eigenspace or cut-space containment passes the
declared comparisons. Maximum energy error is 1.05e-12, subspace error
8.63e-9, same-state entropy error 2.55e-13 and projected/connected product
error 6.00e-15. The two larger reference spectra remain partial.

Raw complex ARPACK reference columns have nonzero Gram defects inside exact
degenerate clusters, despite consistent energies and small residuals. The
original columns and defects are retained; QR is used only to compare the
subspaces they span. They are not accepted as orthonormal production frames.
[SciPy documents](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.eigsh.html)
that complex `eigsh` calls `eigs`, unlike its real-symmetric Lanczos path.
This control does not establish a sorting failure or justify a universal
backend change. The first comparison harness assumed only projector products;
the agent also chose a cyclic string. That incomplete harness attempt is
retained, and the successor checks all chosen words with independent QuSpin
operator products, including their ordering.

## Receiving qualification

An isolated receiving candidate is based on full-chain `c3ee6ab4`, preserving
its construction/feedback work, compact spectral references and tool argument
constraints. The numerical measurement dependencies and old inline spectral
evidence remain readable. C's execution and job owners are unchanged.
The candidate manifest is
`3baf69a2bb98d20b06c1ece1f6f636695cf87bbe4daad2f9fd781542a9e01504`;
its 397 affected Python tests, 52 DSH tests, TypeScript build and ordinary
G0/G1 pass. The initial driver additionally named a nonexistent test module;
its loader failure is retained separately from the corrected run. The earlier
numerical-only review snapshot passes 341 Python checks and G0/G1.

The receiving branch subsequently includes full-chain `2f92d1b2`. That
increment changes only documentation and the canonical task ledger; all
numerical/tool executables remain identical to the qualified source. The
full-chain writer's original events are preserved and numerical receiving
events are appended through the same committed writer. The original tested
candidate is also retained as a local Git bundle before this synchronization.

Completed and provider-interrupted original research outputs reopen through
the receiving reader while both eigensolvers are disabled. Their 60, 62 and
66 numerical files respectively stay byte-identical, preserving completed
jobs, unavailable attempts, measurements and size analyses. The final
large-region TEE continuity repair has the separate 27-test measurement
regression above and passes 58 affected measurement/public-tool tests on the
receiving source. The completed qutrit role also reopens all 79 numerical
files unchanged with both eigensolvers disabled. The final receiving-source
G0/G1 also passes after that repair. Its source manifest is
`01ca0b43a84e151555a9e1dcd021343c70f41379bc3124a46a1e28b9ab864ead`.
Publication and adoption by the active full-chain worktree
remain a receiving-owner action; this candidate does not silently mutate it.

Perturbations, thicker usable TEE regions, generic physical path transport,
public sector ED/archive integration, unresolved fine-reference cases,
larger matched method costs and full-chain adoption remain open. Developer
benchmark recipes and answers stay outside scientific main-agent and lattice
proposer inputs.
