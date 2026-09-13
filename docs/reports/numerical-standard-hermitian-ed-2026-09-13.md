# Standard Hermitian ED and complete requested-frame qualification

This dated report records the standard-library replacement, its original
counterexamples, and the physical lowest-sixteen request. It qualifies the
listed finite computations and consumers. General ED release, useful
thermodynamic studies, and current full-chain receiving
remain separate work.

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

This closes the solver-replacement and selected larger sparse request
increments. The next scientific work is measurement and size/geometry
analysis through the existing study tools, followed by numerical-agent
interpretation and current shared-consumer receiving. No new solver family,
model-specific algorithm or workflow framework is introduced by that order.
