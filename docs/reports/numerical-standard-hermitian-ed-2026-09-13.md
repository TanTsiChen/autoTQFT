# Standard Hermitian ED and complete requested-frame qualification

This dated report records the standard-library replacement, its original
counterexamples, larger lowest-sixteen requests, measurements, actual numerical
research and receiving checks. It qualifies the listed finite computations and consumers. The
full-chain branch has received the solver delivery as `99e134f4`; general ED
release and useful thermodynamic studies retain separate requirements.

## Implementation and decision

The public policy has two choices: default SLEPc block LOBPCG with at most one
standard block generalized-Davidson recovery, or robust GD directly. Both use
the original Hermitian Hamiltonian, requested count and physical double
precision. SLEPc owns iteration, orthogonalization, locking and restart. The
project binds Hamiltonian actions and documented parameters, then checks
physical residuals, orthogonality, coverage and subspace precision.

The qualified runtime is SLEPc/slepc4py 3.25.1 with PETSc/petsc4py 3.25.4,
using matching real-double and complex-double builds, Python 3.12.13, NumPy
2.5.1 and SciPy 1.18.0. Native source and bindings were inspected. These are
ordinary compiler and BLAS/LAPACK builds, without platform optimization.

The requested block has exactly `k` columns. LOBPCG uses basis allowance
`min(n,max(40,4*k))`; GD uses `min(n,max(64,16*k))` and four times the native
iteration allocation. GD handles the region where LOBPCG requires more than
the available `n >= 5*k`. GD's expansion block is `min(k,ncv-k)`; its restart
retains `min(ncv-block_size,max(6,k))` vectors and one previous direction.
These are native parameters, not project-owned restart operations.

Native stopping starts at the physical pair tolerance. Extra constant
tightening was removed after an unchanged wide-bandwidth small control failed
with the unnecessary tighter target and passed with the physical target.
Measured subspace precision can still nominate a stricter target for the one
recovery. No tolerance is relaxed to accept a difficult direction.

Legacy auxiliary padding and selectable native/backend recovery controls are
retired. The live C source closure includes `slepc_solver` and excludes the
historical custom kernel and optional ARPACK/PRIMME controls. Raw optional
comparisons and frozen failures remain available without production authority.

## Counterexamples found during receiving

The first complete seven-space QuSpin campaign passed 69 of 72 cases. Three
dimension-eight degenerate controls failed the lowest-six comparison:
spinless fermion, hard-core boson and spin one-half. The returned residuals
were small, but one lower excited doublet member was missing. The respective
energy discrepancies were `0.0625`, `0.0625` and about `0.03168`.
These are observed lowest-k spectrum errors at fixed k=6, independently of
adaptive window selection.

A direct native PETSc dense-matrix/SLEPc GD reproduction, without the project
Hamiltonian action or returned-frame adapter, reproduced the wrong sequence.
Inspection of `src/eps/impls/davidson/davidson.c` showed a tiny-system restart
default retaining one vector. Explicitly retaining the requested window via
`EPSGDSetRestart` repaired the original six-state requests. Changing the
requested count, choosing favorable seeds or discarding a failed column was
not part of the repair. The original failed campaign remains immutable.

Forty native test methods pass across real and complex builds. Their new
rotated dimension-eight controls include 48 complete requests across the
three-, five- and six-state boundaries. Sixteen seven-of-eight requests remain
native partial returns; their actual returned prefixes are checked against
full diagonalization and do not qualify the original seven-state requests.
The existing 119-of-120 controls likewise retain incomplete native outcomes.
Ordinary small complete-spectrum studies use dense ED; forced partial
execution has no promise of convergence for every allocation.

The corrected QuSpin campaign passes all 72 original cases, including all
6,678 complete eigenstate columns and 72 adaptive ground-span comparisons.
It covers seven local spaces, real/complex/degenerate couplings, two square
axis orders, and finite boson cutoffs two and three. Complete matrices and
eigenspaces, complex overlaps, ordinary entanglement, local measurements,
operator words and strings are compared under independently constructed
basis maps. This campaign does not measure TEE or infer modular data; the
separate topological controls retain that scope.

Removing the old one-fifth-dimension test cap also exposed a consumer defect:
an independently counted complete band did not enable its accurate internal
prefixes without another expansion. The consumer now joins a smaller
prefix to its containing counted band and still requires its own independent
start, exterior and residual/separation precision. The original square
plaquette-field controls recover the required prefixes. Identically biased
internal eigenstates remain rejected even when their containing band is
accurate. A forged containing count is rejected by the archive reader.

## Original physical 3x3 request

The original periodic 3x3 input has two edge qubits per cell, dimension
262,144, and noncommuting field coefficients `1/20` and `3/100`. Its retained
input SHA-256 is
`75c7602542af83713080aaf45adf40511237b757267ce98437fef860d477eff4`.
Both representations request sixteen states, with two independent starts,
pair tolerance `1e-10`, subspace tolerance `1e-7`, and a four-thread C grant.

| Complete public path, including archive reopening | CSR | Matrix-free |
| --- | ---: | ---: |
| Returned/requested columns | 16/16 | 16/16 |
| Elapsed seconds | 303.805 | 520.657 |
| Process peak resident bytes | 3,409,575,936 | 2,967,945,216 |
| Maximum independent physical residual | 4.124e-12 | 4.184e-12 |
| Maximum energy discrepancy against either sparse reference | 3.980e-13 | 4.939e-13 |
| Maximum lowest-four span discrepancy | 3.817e-13 | 3.602e-13 |

C's complete two-stage elapsed time is 825.794 seconds and sampled process-tree
peak is 3,444,752,384 bytes, within the 6 GiB planning allocation. Exceeding
the 600-second time estimate prompted numerical-log reviews and did not
terminate the job. Startup, native progress, return/failure and archive paths
were exercised first on an actual smaller C job and an injected failure.
Both large stages used the standard recovery after the initial method's
failure or incomplete return. This is complete-path evidence, not a controlled
cross-machine or algorithm speed ranking.

Independent QuSpin construction reproduces the physical matrix and compares
both saved frames with two retained 32-state sparse reference runs. Those
references are not a complete diagonalization of dimension 262,144. An
independent exact interval count supports the lowest four-state band, whose
residual/separation leakage estimates are below `1.5e-12`. No higher-rank
exact index certificate is inferred from the sparse references.

The sixteenth column cuts an excited fourfold cluster. It does not supply an
isolated sixteen-dimensional band or its exterior gap. The fine internal
ground-band splitting of about `3.28e-8` also requires a separate state-precision
assessment; agreement of the whole four-dimensional span does not resolve
every internal direction to `1e-7`. These limitations remain in the results.

## Larger complex sparse request and memory estimate

A nineteen-mode open spinless-fermion chain tests the complete dimension
524,288 space, with onsite coefficient 3 and hopping `-3/5-4i/5` plus its
Hermitian conjugate. Its input SHA-256 is
`17979f8ccda6052e1f033c8dc8639345d67b79a51be2bb76e4fe61c23559cdae`.
The original sixteen-state request uses complex128, two independent starts,
pair tolerance `1e-10`, subspace tolerance `1e-7`, CSR and four threads.
No number-sector restriction or reference states enter the solver.

Both default calls reach their 200-iteration allocation with fourteen
converged states. Their standard GD recoveries return all sixteen in 192 and
196 iterations. The entire C job, including archive reopening, completes in
1,064.056 seconds. Its sampled process-tree peak is 25,352,716,288 bytes;
the process's own peak is 25,354,797,056 bytes, within the 24 GiB grant.
The final sixteen-state frame has maximum independent physical residual
`9.557e-11` and Gram error `9.113e-15`.

The independent reference first passes full dimension-256 diagonalization for
the same eight-mode formula. For nineteen modes, a standard 19-by-19 Hermitian
diagonalization and complete enumeration of all 524,288 occupation energies
provide every spectral index. Explicit Slater determinants provide the first
seventeen state columns, including the exterior to the requested boundary.
QuSpin independently constructs the full physical matrix and the ordered
creation-operator basis map. Sparse matrix comparison has zero entry error;
reference-state residuals are below `4.3e-15`. The requested sixteen energies
agree within `2.598e-13`, and every resolved eigenstate span agrees within
`2.878e-11`. This is a complete noninteracting energy reference, not a large
dense diagonalization or an input to adaptive selection.

The producer's fixed sixteen-state window still records unresolved coverage
because it has no lookahead beyond that window. The separate reference
qualification does not rewrite this result or turn two agreeing starts into a
general coverage proof. All original native attempts and C outputs remain
under `larger-complex-large-v18`; the independent assessment is
`larger-complex-independent-v1`.

This run also exposed an underestimated process-memory allowance: the old
planning estimate was 20.292 GB. A bounded dimension-65,536 complex allocation
probe, with two default/GD sequences and 32 iterations per call, reproduced
retained memory after native object destruction and garbage collection.
PETSc's allocation trace reports 0.840 GB maximum owned live allocations,
whereas the whole process peaks at 3.825 GB. The trace does not attribute every
remaining byte, but rules out using live PETSc allocations as the process bound.
Its partial returns are allocation observations, not convergence successes.

The planning function now separately reserves two additional native solver
workspaces for allocator retention and native BLAS work across the calls.
Its estimate is 4.257 GB for that probe and 42.149 GB for the complete larger
CSR request, retaining the existing conservative sparse-assembly allowance.
This is a practical upper estimate with explicit headroom, not a portable
peak certificate, a numerical parameter change or an RSS kill threshold.
The completed v18 computation retains its actual original allocation;
its results are not relabeled as a v19 solve.

The related matrix/action, adaptive, planning, archive and topological-method
tests pass 149 controls. The boundary registry now names standard default/GD
recovery instead of the retired custom fallback. The QuSpin topological
driver forwards actual native iteration events; an ordinary AKLT startup and
injected native failure exercise this exact output path.

## Measurements and geometry under the standard policy

All fourteen independent topological/string controls pass on the v19 source:
seven finite local-space encodings of the same bosonic toric model, six finite
open/periodic AKLT chains and one trivial large-anisotropy control. Their summed
case time is 408.517 seconds. The controls compare independently constructed
Hamiltonians, spectra and ground spans, supplied microscopic S/T actions,
loop/string algebra and ordinary entropies. Maximum supplied S and T action
discrepancies against QuSpin are `8.42e-11` and `5.02e-11`. These are seven
representations of one benchmark, not seven phases or general fermionic
modular inference. The finite AKLT references retain their boundary and length
dependence; an infinite-chain string limit is not imposed on small chains.

The eight noncommuting 2x2/2x3 perturbation controls also pass: 128 returned
columns are checked against 17,408 complete reference levels, with maximum
energy discrepancy `8.89e-14` and resolved-cluster span discrepancy `1.14e-9`.
Actual TEE subtractions and MES objectives are re-evaluated with independent
QuSpin states and physical partial traces. Maximum TEE discrepancy is
`6.29e-14`; MES objective and independent-minimum discrepancies are below
`1.0e-14`. Each of three cuts retains 48 native optimization starts; cylindrical
cuts additionally have sixteen independent reference starts. The eight cases
take 66.560 seconds. This successor uses the standard native policy and retains
the earlier campaign unchanged.

Weak-field cylindrical cuts retain four finite minima with nonzero mutual
overlap. A one-edge cut can instead have many shallow minima with unresolved
basis directions; no four-vector basis is manufactured from them. For the
stronger field `h_x=4/5`, `h_z=12/25`, the 2x3 fourth/fifth levels meet within
the original uncertainty. Its four-state subspace remains unsupported. The
2x2 exterior gap alone does not justify carrying that interpretation to 2x3.
Finite entropy combinations keep thermodynamic gamma unset.

The existing geometry and finite-size tools reopen these eight archives and
the original weak-field 3x3 CSR result without changing any source evidence.
At `h_x=1/20`, the 2x2 and 3x3 four-state splittings are about `0.0106622` and
`0.000582563`; their returned exterior gaps are about `3.71758` and `3.63871`.
The 3x3 counted exterior lower estimate remains `2.57504`, distinct from the
returned fifth level. Fixed-width 2x3 growth is kept outside the square-growth
family. Two square sizes return `insufficient_points` under the declared
extrapolation control and supply no bulk gap or topological GSD. This checks
useful finite evidence and refusal of an unsupported limit, not a completed
two-dimensional scaling study.

These results are retained as `quspin-topological-v19`,
`perturbed-entropy-standard-v1` and `standard-geometry-assessment-v1` under
the same external numerical-standard-ED work root. Actual small startup and
injected-failure probes qualify the native progress paths before their runs.

The fresh matched-size cohort also passes all ninety declared cases: six
families, lengths six through ten, and ordinary, omitted-lowest and biased-
boundary conditions, using the previously unused seed `20260913`. The families
cover critical/massive/edge fermion chains, ferro/antiferromagnetic Ising and
tunneling splittings. All thirty ordinary cases and sixty injected negative
controls are assessed against complete finite diagonalization. Deliberately
wrong outputs must remain unaccepted. The campaign takes 158.269 seconds with
four numerical threads and retains its original pair/state requirements of
`1e-8` and `1e-5`; these are qualification allocations, not changes to the
physical studies' stricter requirements.

The two analytic full-Fock chains independently check the conditional scaling
consumer: the critical series remains compatible with zero limit, while the
massive series retains a positive interval containing its known mass. The
declared inverse-boundary-length models include their Taylor-remainder bound.
The other four families retain raw size evidence without an invented
asymptotic model. Reference laws and injected faults do not enter ordinary ED.
The complete case and scaling reports are in `standard-size-controls-v1`.

## Current shared consumers

The isolated receiving commit `aee04692` applies numerical delivery `50397a75`
to full-chain base `40a1ec06`. All 226 affected Python tests and seven actual
DSH composition cases pass, including persistent computation across agent
disposal, reconnection/collection, sector accounting and blind continuation.
The separate numerical-branch G0/G1 also passes on `50397a75`.

The first receiving gate exposed a missing SLEPc reference-index entry in the
selected delivery. Successor `47645c63` receives the numerical contracts and
reference entry, corrects the fresh program's backend label, and passes G0/G1,
all program-schema checks and the changed numerical DSH composition case.
Historical backend labels remain accepted for old program records. The failed
gate and initial missing/nonexecutable package-manager startup controls remain
retained; they did not terminate a scientific computation.

Concurrently, the full-chain owner received the same numerical delivery as
`99e134f4` and recorded its own 256 focused controls. Its realization sources,
worker, DSH package/profile sources and numerical skill are byte-identical to
`aee04692`; receiving prose and source inventories have their own bindings.
The active full-chain worktree is not modified by this numerical qualification.
The associated records use `receiving-v20-*` and `receiving-v21-*` under the
same external work root. Shared-consumer success is not phase evidence.

The full-chain owner subsequently received the measurement/size qualification
and backend metadata as `e5551f13`. The size-precision repair described below
is separately qualified in receiving source `3cbcc401`: 172 affected Python
tests, seven actual DSH composition cases and ordinary G0/G1 pass. A first DSH
attempt failed during module loading because shared runtime dependency links
were broken. A separate installation from the same package lock passes all
seven cases in 44.32 seconds. The original failure is retained, no scientific
job was terminated, and the shared installation was not modified.

Full-chain `3aa27115` also added original-state reuse in fresh blind studies.
Receiving `46755493`, based on `e5551f13`, adapts the same precision repair
through its historical reference resolver. Both the current and historical plan
regressions fail before the repair and pass afterward. All 179 affected Python
tests, eight actual DSH cases and ordinary G0/G1 pass, including the new historical-state
composition. An initial test command named two nonexistent modules; that
selection error and the corrected six-suite run remain separately recorded.
Public reuse of both retained studies, with zero new-run
allocation, also preserves all 32 original precision assessments without
diagonalization or state-array loading. The independently owned full-chain
worktree and its ongoing research changes are not modified.

## Actual scientific study and original-precision repair

An actual target-blind `gpt-6-astra` / `max` numerical role completed in
1,399.791 seconds on frozen source `aee04692`. It received the physical
Hamiltonian and a same-policy small pilot, with no independent reference or
expected phase answer. It selected four unchanged-field periodic tori, seven
measurements and one comparison of prefixes `q=1..8`. C completed and collected
all four jobs. The three sparse requests used standard robust GD, two starts
at each of eight and sixteen states, enabled independent counting, physical
pair tolerance `1e-10` and state tolerance `1e-7`.

| Torus | Full dimension | C elapsed (s) | Sampled peak RSS (GB) | E4 - E1 | E5 - E4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2x2 | 256 | 0.553 | 0.119 | 0.01066221 | 3.71757826 |
| 2x3 | 4,096 | 4.636 | 0.215 | 0.01023521 | 3.66137893 |
| 2x4 | 65,536 | 66.724 | 1.031 | 0.01363792 | 3.63098689 |
| 3x3 | 262,144 | 338.391 | 3.573 | 0.00058256 | 3.63871291 |

The sparse jobs each received four threads and 16 GiB. The largest used
489.80 sampled CPU seconds and reached 1.92 sampled cores; this is observed
use under its allocation, not a parallel speedup measurement. Its startup
output was inspected after 24.02 seconds, with five in-computation inspections
and a maximum uninspected interval of 99.09 seconds. Four explicit review
actions across the longer jobs retained actual native progress and continued
the work. Review estimates did not terminate computation.

Independent assessment compares all 304 returned columns: 288 against
complete references and the sixteen 3x3 columns against an independent
32-state sparse reference. All compared energies agree within `3.91e-13`.
All 273 assessed gap intervals contain their reference quantity. Ten strict
eigenspace comparisons remain unresolved: eight fine high-energy 2x2 clusters
with retained reference-conditioning limitations, and two near-degenerate
3x3 directions with errors about `1.93e-6`, above `1e-7`. They are not passing
state comparisons. The 3x3 lowest-four span error is `1.78e-11`, while its
original individual-prefix precision failures remain visible. A partial
32-state reference does not certify the entire perturbed spectrum.
The two 3x3 direction mismatches are state-precision failures; the energy
comparison does not show a lowest-k spectrum error. The eight reference-limited
comparisons also cannot establish one. Neither result is diagnosed as missing
degenerate ground states.

The seven actual measurements comprise 144 MES attempts and 21 local-region
cases. Independent QuSpin evaluation agrees within `1.16e-14` for the entropy
objectives and `5.29e-14` across the local-algebra quantities. The one-site
entropy search still finds only one qualified direction. Winding-strip searches
find four minima with finite Gram errors `0.00272439` at 2x2 and `0.000151640`
at 3x3; unqualified attempts and nonorthogonality remain retained. No basis
repair supplies modular data. The role performs no TEE or S/T measurement.

The analysis distinguishes a split four-state band from exact finite GSD,
and fixed-width growth from growth of both cycles. Splitting does not decrease
monotonically at width two. The measured local-algebra deviations remain
finite there and decrease substantially at 3x3 on the selected supports.
Two square sizes with different parity do not justify an asymptotic fit.
The role retains missing correlation-length and geometry evidence and makes
no bulk-gap, thermodynamic GSD, topological-phase or category claim. Its
proposed follow-ups concern physical size/geometry and justified precision
needs, rather than a new solver algorithm. This is one known-Hamiltonian
research calibration, not general autonomous scientific yield.

The final evidence audit found a real consumer defect: `compare_sizes`
re-screened the run summary without the original dense subspace tolerance.
All eight selected dense-prefix precision projections lost information; this
caused the frozen analysis to incorrectly describe that precision as
unassessed. The original analysis is not relabeled as fully correct. The
repair consumes the existing bound prefix resource directly, preserving
original support, uncertainty and coverage. An existing geometry regression
now checks both supported and unsupported original assessments and fails
before the repair.

A separate public reanalysis recollects the same four C jobs and preserves
all 32 original prefix assessments exactly. Hamiltonian compilation,
diagonalization, state-array loading and re-screening are disabled during this
check. All 87 original numerical files and the original worker ledger remain
unchanged. Bulk-gap and topological-GSD fields remain null; the correction
restores evidence without promoting unresolved subspaces or changing physics.

The retained roots are `standard-entanglement-research-v1`,
`standard-entanglement-assessment-v1`,
`standard-entanglement-final-audit-v3` and
`standard-size-prefix-reanalysis-v1`. The current historical receiving uses
`standard-size-prefix-history-v1`. They contain original manifests, sources,
failed strict audits, independent comparisons and the separate corrected
analysis. Small and injected-failure controls precede the full independent
assessment. Receiving records use `receiving-v22-*` and `receiving-v23-*`;
the source repair does not change eigensolver parameters or remint completed results.

## Retained sources and checks

The runs use persistent immutable snapshots over baseline `60cb830c`.
`candidate-source-v14` owns the physical 3x3 run;
`candidate-source-v18` owns the corrected restart and QuSpin campaign. The
large request's `k=16` GD restart parameters are unchanged by the later explicit
setting. Its source-bound result is not relabeled as a v18 computation.
Both original archives were separately reopened with v18: all sixteen saved
files remain unchanged.

The v18 adapter SHA-256 is
`494515d76fd061134b1c6adcc8b906668a352faf199ebc6eb892efcb3cbb2fb2`;
the v14 adapter is
`3ff351907fb92a524cb1999d6e5adabc4e29bc6166443d1c939c8b7f3bb4974d`.
Each snapshot also retains the complete per-file manifest. Logical experiment
roots are `public-physical-large-v14`, its independent assessment,
`quspin-local-spaces-v16` and `quspin-local-spaces-v18` under the persistent
numerical-standard-ED work root.

The counted-prefix increment passes 180 affected tests: adaptive windows,
size controls, matrix-free actions, physical archives, partial studies and
shared numerical planning. Its 47 original full-reference qualification tests
also pass. The final native restart increment passes both twenty-method
scalar suites and reruns the 31 adaptive, 26 partial-study and eighteen
archive tests. Conserved-sector and finite-size checks pass in the preceding
affected-consumer run. No inference is drawn from raw optional PRIMME tests
skipped in the standard runtime.

Scientific fixtures from retired public backend tests were moved to the
common standard-policy qualification and adaptive partial-return tests.
Original nested multiplets, forced twenty-four-state requests, precision
failures and omitted-state adversaries remain tested. Tests of retired
custom continuation mechanics are historical evidence, not live contracts.

This qualifies the solver replacement, selected larger sparse requests,
listed finite measurements, an actual research episode with its retained
interpretation defect, and the corrected size consumer. The remaining work
concerns broader research yield and justified physical geometry/modular
questions through the existing tools. Useful thermodynamic and general
modular conclusions require their own physical evidence. No new solver family,
model-specific algorithm or workflow framework is introduced by this increment.
