# Seven local spaces, nonlocal observations and independent references

This dated qualification tests finite Hamiltonians, states and measurements
for seven local-space families. It also tests known toric-code modular actions
and finite AKLT string order. It does not identify the phase of an unknown
Hamiltonian, establish universal adaptive coverage, reproduce paper-scale FCI
results, or qualify a general MES/TEE/chiral estimator.

The work key is `numerical-seven-spaces-npy7ou98`. All runs use fresh external
directories under that key; original failed cases and arrays remain unchanged.
Production definitions and ordered products are at `eed61d79`; modular controls
at `96810ee2`; AKLT controls at `506280ce`; the corrected external block reference
at `8345315f`; general-action parallelism at `0fc9a6ee`; bounded external
continuation at `a546f037`; measured task-grain correction at `8e9b8e90`.
The last commit is the final numerical source for this qualification. Later
documentation does not change these source bytes.

## Shared implementation and exact conventions

`lattice.operators.standard_local_space` returns ordinary v2 definitions.
There is no new physical schema, geometry adapter, eigensolver or execution
stage. Custom local spaces remain supported. Geometry first expands the finite
lattice and owns its ordered factors; Hamiltonians, state columns, Jordan–Wigner
grading and measurement regions all consume that same mapping.

| Family | Local basis and normalization | Grading |
| --- | --- | --- |
| Spinless fermion | `0, 1`; annihilation, creation, number | even, odd |
| Spinful fermion | empty, up, down, `c_up† c_down† empty`; the down annihilator includes the internal minus sign | even, odd, odd, even |
| Hard-core boson | `0, 1`; unit ladder matrix elements | all even |
| Boson | `0 ... n_max`; ladder elements `sqrt(n)`; explicit inclusive cutoff | all even |
| Spin 1/2 | descending m, hbar=1, S rather than Pauli matrices | all even |
| Spin 1 | descending m, hbar=1 | all even |
| Spin 3/2 | descending m, hbar=1 | all even |

Particle parity strings and `exp(i*pi*Sz)` are physical local operators; they
do not alter grading. Finite boson ladder matrices define a truncated model.
They are not interchangeable with projecting an already-completed expression
in an infinite occupation space. Comparing two separately truncated models
does not establish cutoff convergence.

The public `measure(kind="products")` accepts explicitly ordered local operator
words, including repeated factors, fermion odd-odd products, strings and loops.
It returns the full projected matrix, original-column expectations and the
mean in P/q. An optional split supplies the connected correlation. Crucially,
the compiler acts with AB in the full Hilbert space before forming V†ABV;
multiplying V†AV and V†BV would insert an unphysical intermediate projection.
Non-Hermitian products remain non-Hermitian. The separate Hamiltonian entry
still requires exact Hermiticity. No original state or its phase is rewritten.

All approximate physics uses float64 or complex128. Reduced precision is
rejected before conversion. Real symmetric Hamiltonians retain real arithmetic;
complex input vectors and genuinely complex operators retain complex doubles.

## Complete finite-space comparisons

`qualified-01` at `eed61d79` passes **216/216 comparisons**, comprising **144
distinct model documents after removing the chain order and identifier**.
The denominator is eight local-space/cutoff configurations, three physical
parameter seeds, three chain variants, and three square variants in two axis
orders. Six families have 27 comparisons each; bosons have 54 because both
`n_max=2` and `3` are exercised. Real, complex and deliberately decoupled
degenerate inputs are included. Dimensions range from 8 to 256.

Independent QuSpin native creation operators determine the fermion basis map
and its signs. The external Hamiltonian and ordered products are constructed
with QuSpin operators, without our JW code or Hamiltonian matrix. Comparisons
include the entire matrix, action, spectrum, every dense eigenspace cluster,
complex inner products, local/connected/string matrix elements, same-state
entropies, Schmidt weights, physical reduced density matrices and ground-space
mixtures. In total **20,034 complete-spectrum state columns** are exercised.
Mixed-parity fermion columns retain their original Schmidt diagnostics and
null physical entropy fields where the physical applicability test fails.
Degenerate bases are compared as subspaces, not column by column.

Representative maximum errors in that cohort are:

| Comparison | Maximum error |
| --- | ---: |
| Full Hamiltonian matrix | 1.58e-16 |
| Complete spectrum | 3.38e-14 |
| Complete eigenspace comparison | 1.16e-11 |
| QuSpin same-state entropy | 1.07e-13 |
| Physical reduced density matrix | 1.03e-10 |
| Public ordered-product matrix | 2.23e-15 |
| Actual adaptive ground-space leakage | 8.83e-10 |

The partial-solver denominator is separate: **129 actual adaptive ground-space
recoveries**, **81 initial native-size inapplicabilities**, and **six unresolved
window-growth cases**. Small sizes can violate SciPy LOBPCG's working-block
constraint; an explicit matrix-free request is not silently converted to a
dense solve. All complete-spectrum/action/measurement checks still run. In the
six growth-limited cases, the threefold ground space exceeds the returned
two-state window and is correctly labelled unresolved.

The earlier literal-definition baseline `baseline-01` on `b306b69c` retains
122 passes and four failed forced-iterative comparisons out of 126. Those four
failures are the same kind of honest small-size growth refusal, not accepted
incomplete ground spaces. Ordinary method selection can use its applicable
complete dense route. Neither the baseline failure nor the later explicit
unresolved accounting proves universal spectral coverage.

Both the first parallel-source cohort `qualified-02` and final-source
`qualified-final` pass **216/216** with the same partial-solver accounting.
All **3,951 arrays in 783 archives** are byte-identical to `qualified-01`;
their dtypes are 2,655 float64 and 1,296 complex128. The final cohort takes
355.94 seconds including process startup and peaks at 338,935,808 bytes RSS.
`final_evidence_review.py` and `final-evidence-review.json` retain the complete
final array comparison, dtypes, unchanged file hashes and terminal accounting.

The additional `boson-sector-control` passes **4/4** comparisons of a three-site,
number-conserving Hamiltonian with two bosons. Cutoffs 2, 3 and 4 give identical
complete six-dimensional sector Hamiltonians, energies, ground projectors and entropy,
also agreeing with QuSpin's native fixed-N basis. Cutoff 1 removes doublons,
changes the sector dimension to three, and shifts the ground energy from
-2.49273843 to -1.36275484. This is an explicit successful cutoff test for
that sector, not an infinite-boson or production sector-adapter qualification.

## Toric loops, strings and modular actions

The contributor branch contains a particularly useful known control: the
square-lattice toric code with distinct horizontal and vertical edge factors,
including at circumference two. The model implements star/plaquette terms
and crossing noncontractible loops. Its anyon construction has the standard
[Kitaev reference](https://arxiv.org/abs/quant-ph/9707021).

The test realizes this **same bosonic toric order** in all seven local spaces.
Spinless fermions use adjacent even pairs; spinful fermions use empty/double
occupancy. Higher local dimensions retain their unused levels with explicit
positive penalties. These are full physical-space ED calculations, not
post-solve removal of unwanted states. They are seven encodings, not seven
different phases or a general fermionic modular-category calculation.

For the 2x2 torus, dimensions are 256 for spin 1/2 and hard-core bosons, 6,561
for spin 1 and the selected boson cutoff, and 65,536 for the two fermion
encodings and spin 3/2. A 3x3 spin-1/2 torus has dimension 262,144. The expected
ground multiplicity is four, E0=-2L², and the first exterior gap is four in
the declared normalization.

The control supplies an explicit lattice rotation and a Z2 link-field shear.
A separately constructed QuSpin SWAP/CNOT action is compared on full-space
random vectors and on the ground space. The charge/flux frame follows fixed
physical holonomy seeds and a declared Fourier transform, with labels
`1,e,m,epsilon`. It is not found by fitting a matrix to an oracle.

The expected S is the toric 4x4 sign matrix divided by two; T is
`diag(1,1,1,-1)` in these conventions. Checks include Hamiltonian covariance,
ground-space leakage, both modular matrices and their relation, crossing-loop
anticommutation, contractible-loop identity, and an open string producing a
pair of excitations at E0+4. Local indistinguishability and the entropy of the
same actual ground columns are compared as well.

The original seven-encoding cohort `topological-01` passes. The 3x3 comparison
in `topological-02` passes in 40.45 seconds, with S/T analytic errors below
2.18e-12 and entropy error below 7.29e-14. The corrected-reference cohort
`topological-03` and parallel cohort `topological-04` each retain 16/17 passes;
the remaining failure is the periodic 10-site AKLT external block reference
discussed below. All eight toric cases pass in both cohorts. These timings are
observations on a shared host, not controlled throughput guarantees.

The final-source `toric-final-audit` passes **8/8**. It revalidates the original
`topological-04` ED frames with public `low_energy.validate_pairs`, checks the
identical physical input, and reruns QuSpin and every modular/string/entropy
comparison using `8e9b8e90`. It performs no new autoTQFT eigensolve. Original
input and array hashes are checked before and after. All eight Hamiltonians
use the unchanged monomial row path. Maximum analytic S/T error is 4.83e-12;
the 3x3 case remains below 2.18e-12. The replay script, source, current pair
checks and original producer are explicit retained evidence.

## AKLT finite strings and a trivial negative control

The spin-1 chain uses H=sum[Si.Sj+(Si.Sj)²/3+2/3], with binary64 coefficient
values retained exactly in the input document. Periodic and open lengths
4, 6, 8 and 10 use the same solver policy, with complete dense diagonalization
only where the declared small-matrix route applies. An independent finite
bond-dimension-two MPS supplies the ground-space reference: one state on a
periodic chain and four boundary states on an open chain.

At every separation the test compares ordinary `<Sz_0 Sz_r>` with
`<Sz_0 exp(i*pi*sum_{0<j<r} Sz_j) Sz_r>`, through the public product API,
QuSpin and the finite MPS. Entropies use the same physical columns and both
contiguous and disconnected regions. The minus sign in the infinite-chain
string value **-4/9** follows this operator convention; it agrees with the
[AKLT MPS/string discussion by Pei and Clark, section 5](https://arxiv.org/html/2105.08579v1).
Finite values are checked against the finite MPS, not forced to that limit.
Open-chain P/4 and the periodic pure state are different states and are
compared accordingly.

The final-source `aklt-final` passes **9/9**, with fresh autoTQFT and external
solves. All 18 original energy/state arrays in nine archives are byte-identical
to their pre-parallel `topological-02` counterparts and remain float64.
The maximum first-12 spectral discrepancy is 1.63e-14, the maximum correlation
discrepancy against QuSpin or finite MPS is 1.43e-14, and the maximum same-state
entropy discrepancy is 1.92e-12. At separation r=L/2:

| L | Boundary/state | String correlation | Ordinary Sz correlation | First exterior finite gap |
| --- | --- | ---: | ---: | ---: |
| 4 | periodic pure | -0.476190476190 | 0.285714285714 | 0.666666666667 |
| 6 | periodic pure | -0.448087431694 | -0.098360655738 | 0.695731458689 |
| 8 | periodic pure | -0.444850700792 | 0.032906764168 | 0.699698244359 |
| 10 | periodic pure | -0.444489602384 | -0.010973379394 | 0.700183746047 |
| 4 | open P/4 | -0.444047619048 | 0.146428571429 | 0.897911731719 |
| 6 | open P/4 | -0.444439440341 | -0.049315438660 | 0.796902463561 |
| 8 | open P/4 | -0.444444382515 | 0.016458398359 | 0.758698266140 |
| 10 | open P/4 | -0.444444443680 | -0.005486875536 | 0.739688944848 |

This finite sequence distinguishes persistent string order from the decaying
ordinary correlation. Acceptance uses the independent finite MPS, not a fitted
thermodynamic extrapolation. The displayed gaps are finite-system comparisons
with QuSpin; they do not certify an asymptotic bulk gap or the native solver's
general coverage policy.

A six-site H=sum(Sz_i)² product state supplies a trivial control with zero
string order. Omitting the intervening string factors must also change the
AKLT observable. These checks prevent a generic nonzero local correlation from
being mistaken for the nonlocal order. Modular S/T is inapplicable to this 1D
SPT control; no placeholder matrices are manufactured.

## External references also need coverage checks

In the pinned optional runtime (QuSpin 1.0.1, SciPy 1.18.0, NumPy 2.5.1), the
unshifted scalar ARPACK call on the six-site product control returned energy
one and omitted its unique exact zero-energy ground state. The independently
checked diagonal has levels 0...6 with multiplicities
`1,12,60,160,240,192,64`. All 18 recorded calls over three seeds, three requested
counts and QuSpin/SciPy-CSR representations repeat the miss, despite tiny
residuals. Dense diagonalization and our retained adaptive result contain the
ground state. `external_reference_audit.py` and `zero-reference-audit` preserve
the reproduction, all returned frames and runtime details.

The [ARPACK initialization documentation](https://github.com/opencollab/arpack-ng/blob/master/SRC/dsaupd.f)
describes forcing the starting vector into the range of the operator. Losing
an exact nullspace is consistent with that mechanism. This is a scoped
observed input/runtime limitation, not a general assertion that QuSpin is
incorrect. A declared negative energy-origin shift restores the zero state
here; it is not shift-invert and does not change the physical Hamiltonian.

Shifting still does not guarantee degeneracy coverage. On the six-site open
AKLT chain, scalar ARPACK missed one state in a fivefold excited multiplet;
the first-12 spectral discrepancy was 0.0463034. Complete QuSpin diagonalization
agreed with our first 12 values within 1.20e-14. A standard SciPy LOBPCG block
solve on the independent QuSpin Hamiltonian agrees within 1.25e-14. The
`aklt-reference-audit` retains that complete-spectrum check.

The optional large reference therefore retains both scalar ARPACK and a
24-column standard SciPy LOBPCG solve, compares 12 block states, checks physical
residuals/orthogonality, and keeps scalar disagreements visible. Complete small
spectra and analytic ground spaces remain independent coverage checks. Both
our adaptive path and the external block path can use SciPy LOBPCG: independent
Hamiltonian construction is established, but two wrappers are not independent
eigensolver implementations. No residual or repeated-start test is promoted
to a general completeness certificate.

The larger periodic AKLT reference also exposed finite-precision stagnation
in the first native block call: the largest residual among its first 12 states
was 2.45e-7. A standard continuation from the entire returned block reduced
that to 3.83e-11 in the retained probe. The final helper permits at most two
native calls, saves both original frames and warnings, and retains its quality
thresholds. A continuation is not an independent start. Original failed
references remain separate evidence.

## Cost, parallelism and follow-up scope

The larger AKLT run exposed an implementation gap: nonmonomial local
factors bypassed the threaded row action and executed serial tensor
contractions. At `0fc9a6ee`, those contractions use disjoint RHS-column tasks
within the existing thread grant and whole-block memory allowance. Every
element keeps the same term and contraction order. Worker failures are joined
before return; observational failures do not change values.

The retained action experiment uses the same 59,049-dimensional AKLT matrix
and 24 real columns. Three serial whole-block calls take 0.707–0.728 seconds;
four-thread column partitioning takes 0.264–0.285 seconds, with byte-identical
output. Splitting into four pieces on one thread does not accelerate it
(0.758–0.782 seconds). This isolates a useful parallel action improvement;
whole-solver timing is assessed separately.

The first dispatch rule over-weighted term count and regressed small blocks.
The same-input crossover control measures 8-site AKLT actions with 8 columns
at about 0.023 seconds on one thread versus 0.18 seconds on four; with 24
columns the corresponding times are 0.053 and 0.14 seconds. For 10 sites and
24 columns, four threads improve 0.80–0.83 seconds to 0.49–0.51 seconds, while
an 8-column block gains nothing. Every compared action is byte-identical.
The final dispatch therefore reuses the existing minimum vector-data grain,
bounded by the caller's grant and available columns. It no longer multiplies
the scheduling weight by term count. There is no spin-family or dimension
veto. A one-column dense-local action has no independent columns to distribute.

Runs request four threads on the shared development host. Small kernels may
use fewer; logs record actual action workers. Long cohorts use frozen source,
independent tmux compute/progress windows and fresh output roots. The 4-GiB
per-solver allocation is an upper planning estimate, not a wall-time or RSS
kill threshold. Concurrent work is reviewed against available host memory.

The final 10-site periodic solve takes 322.24 seconds versus the original
362.06 seconds; the open solve takes 730.28 versus 1,052.38 seconds. They retain
the same 713 and 2,134 action calls, respectively, with byte-identical returned
arrays. Maximum action workers increase from one to four under the same grant.
The 8-site cases take 26.40/71.09 seconds versus 23.20/62.12 seconds before the
change, with the same single-worker dispatch at these block sizes. Shared-host
cohort times do not establish a universal speedup. The final nine-case AKLT
process, including references and measurements, takes 1,197.05 seconds and
peaks at 873,168,896 bytes RSS.

Coverage cost remains a concrete follow-up. The 10-site open solve includes
two 600-degree polynomial checks costing 435.76 seconds in the final run,
versus 671.13 seconds originally. They use different seeds and remain unresolved
at their original higher boundary; retained polynomial evidence supports a
lower four-state prefix on reassessment. Open lengths 8 and 10 retain a
`partially_stable` window with diagnostic candidate q=4; general lowest-index
coverage remains unresolved. Improving useful-prefix reassessment and native
action cost requires separate matched tests. Deleting those checks or relaxing
precision would not establish an equivalent result. External MPS agreement
verifies these finite ground spaces without upgrading the native coverage claim.

Hu's `hu/lattice-numerics-architecture` repository branch at `56a64531` and
fork branch at `8b42e385` were inspected; the relevant model definitions are
unchanged between those revisions. The files under `lattice_numerics/models/`
include these useful controls:

| Model | Declared reference geometry/filling | Relevant comparison |
| --- | --- | --- |
| Toric code | square torus with distinct horizontal/vertical edges | exact four-state space, loops and modular data; used here |
| Honeycomb spinless fermion | 4x6 cells, 48 modes, 8 particles; nu=1/3 per cell | fixed-number spectrum, two-cut MES and finite S |
| Honeycomb hard-core boson | 4x4 cells, 32 sites, 8 particles; nu=1/2 per cell | band geometry, fixed-number spectrum, MES, S and declared T ambiguity |
| Checkerboard hard-core boson | 4x5 cells, 40 sites, 5 particles; nu=1/4 per cell | four-state group, MES and finite S including the reported correction |

[Zhu, Sheng and Haldane](https://arxiv.org/abs/1305.2255) provide the cited
flat-band MES/modular benchmark. Reproducing those results requires their
actual filling, size, boundaries, Hamiltonian and state-selection conventions;
the present encoded controls do not reproduce them. The rectangular fermion
and checkerboard profiles supply no T oracle. The source's published targets
and separately computed finite references must retain their distinct roles.
Fixed-particle sectors and a qualified MES/transport route are subsequent
scientific work, without adding a second geometry map or default QuSpin stage.

## Validation and reproduction

The 93 affected Python tests pass, including all seven exact local algebras,
truncation boundaries, complex/fermionic products, original-array preservation,
public measurement reopening, and serial/parallel equality against complete
dense Hamiltonians. The 35 matrix-free tests pass again after serializing
observer callbacks and after the final task-grain correction. Structural
inventories and the privacy self-test pass.
Ordinary G0/G1 passes at `506280ce` in 284.78 seconds with peak RSS
3,109,437,440 bytes, at `0fc9a6ee` in 310.30 seconds, and on final `8e9b8e90`
in 343.54 seconds with peak RSS 2,884,206,592 bytes. The six selected real-DSH,
scripted-model numerical integration controls pass in 22.14 seconds. Initial
DSH attempts failed before numerical work because the local work root,
pinned CLI and package-manager path were incomplete; their logs remain.
No model-provider call was made and no C implementation changed.

The final qualification comprises 216 complete finite-space comparisons,
eight retained toric-frame revalidations with newly computed external
references/measurements, nine fresh AKLT/product comparisons, and four boson
cutoff-sector comparisons. These have different scientific denominators and
are reported separately. Every compute process has reached its terminal;
completed passive watchers are closed and evidence remains unchanged.

Reproduction commands and optional environment setup belong to
[Install and operate](../INSTALL_AND_OPERATE.md#bounded-low-energy-numerical-producer).
Each report binds exact inputs, source hashes, versions and selected threads.
The lifecycle inventory marks the two QuSpin drivers claim-scoped; production
does not import them or require QuSpin.
