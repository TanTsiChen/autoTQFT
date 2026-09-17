# Matrix-free low-energy ED qualification

The D worktree now computes finite-product-space low-energy states without
assembling a global Hamiltonian or invoking a dense index guard. A retained
18-qubit control exercises compilation, adaptive block solves, independent
starts, state persistence and reopening through the qualified C executor.
This completes the selected matrix-free increment. D remains in progress for
broader coverage qualification and the E-owned live numerical-role connection;
no phase, release or scientifically sufficient size-series claim is made.

This extends the [first bounded D qualification](low-energy-ed-qualification-2026-09-09.md).
The inherited baseline remains `dc2f13e35ae19b98032b5b710fbae3b2b04922a4`
plus the supplied full-chain source snapshot with manifest
`cd3a3b0d0e72aab2c3a6294d51f3614303ba73aa2cdd2ce5f70cfc6e7894ceeb`.
The final numerical source manifest is
`a298559a24882af3e216e86e945169838257848660366a556e4120545d37e646`.
The exact local evidence root and final source are recorded in the ignored
`.autotqft/d-matrix-free.json`; portable handoff paths are relative to that
root. The completed initial and final executions retain separate immutable
inputs, source copies, request bindings and outputs.

[`matrix_free.py`](../../prototype/autotqft/realization/matrix_free.py)
compiles the existing interpreter's finite local actions, including boundary
winding and adjoints. An inhomogeneous fermion operator is split into its
even and odd transitions; the latter carries the parity matrices on all
preceding factors. Multiplying these tensor products in the declared operator
order preserves intermediate-state signs and repeated-factor products.
Exact coefficients and local matrices are simplified once during compilation.
The iterative action performs no symbolic column evaluation and stores no
product-basis tuple list or global sparse entries.

Hermiticity is checked before numeric conversion. Canonical product strings
usually cancel exactly against the adjoint. When linearly dependent strings
prevent direct matching, the compiler checks the exact normalized Gram identity
for `D = H - H†`: each term in `Tr(D†D)/dimension` factors into traces of small
local matrix products. This covers cancellation between distinct local
representations without constructing the full operator. Nonzero defect fails
the physical check; an unresolved exact identity or compilation allocation
refusal remains unavailable. Numeric symmetrization follows the successful
exact check and has a retained coefficient-conversion error estimate; it does
not repair a physically non-Hermitian input.

The action supplies `matvec` and block `matmat` through SciPy's `LinearOperator`.
Products with at most one nonzero entry per local row use chunked index and
amplitude maps. Other products apply the small local matrices to reshaped
state blocks. Every physical row is visited; `chunk_rows` partitions work and
never truncates the Hilbert space. Infinite local spaces require an explicit
physical projection, which this increment does not supply. Parity expansion
and exact compilation can themselves become expensive; this is not a claim
of efficient compilation for every finite operator expression.

[`solve_matrix_free`](../../prototype/autotqft/realization/low_energy.py)
uses the existing SciPy LOBPCG solver. It refuses the `5*k > dimension` dense
fallback and records the resulting method limit separately from the requested
maximum window. The sparse `solve` route and its budgeted indexed reference
check retain their previous meanings. Returned residuals and orthogonality
are checked using block actions. No full projector is built when comparing
subspaces: the comparison uses block overlaps and projection leakage.

The scalable evidence protocol requires at least two independent random
starts at each block size, agreement of the returned energies, agreement of
every candidate subspace, a comparison with an expanded block, and the
requested exterior levels. It keeps every observed competing isolated prefix
under the declared ratio rule. Counts are selected from these observations;
no category data or expected ground multiplicity enters a numerical request.
Allocation exhaustion, missing expansion evidence and failed starts remain
unresolved, with a previous valid frame retained when available.

Successful comparisons produce `window.status = empirically_stable`, while
`quality.coverage` remains `unresolved` and the ordered-energy error estimate
remains absent. One adversarial test consistently omits the same exact ground
state across starts and block sizes: it passes stability with a false `q=3`
candidate for the four-dimensional reference ground space. This demonstrates
the limitation instead of treating stability as a multiplicity certificate.
The default `prefixes`/`observe` path refuses such unconfirmed prefixes.
An explicit `allow_empirical=True` can request ordinary local and EE/ES
diagnostics with `prefix_basis = empirical_block_stability_only`; those
observations carry no stronger spectral or phase authority.

[`low_energy_run.py`](../../prototype/autotqft/realization/low_energy_run.py)
is the standalone D producer and reopener. It writes a fresh physical-only
input, summary, NumPy energy/state archive and content inventory. Reopening
requires the manifest digest supplied by its caller, checks the complete
inventory and physical basis, and revalidates every returned eigenpair using
the rebuilt matrix-free action. It does not run an eigensolver. Failed attempts
reopen as failures. The empirical comparisons remain bound producer
diagnostics; reopening does not recompute them or grant index coverage. C's
collected output inventory binds the manifest independently of the producer's
own digest file.

The final retained C job has request digest
`07975c8baff135a777be68be1fcdbdc6fbf3fbda39794589ac1504c62d5d4779`.
Its ten stages solve and reopen each of the following five cases. All use
complex128, SciPy 1.18.0 and NumPy 2.5.1, one native thread, initial count 2,
maximum count 12, two independent starts, relative pair tolerance `1e-8`,
subspace tolerance `1e-5`, ratio limit `0.1`, and two requested exterior levels.
The successful cases allow 200 iterations; the failure control allows one.
Small cases use a 512 MiB numerical allocation; the 18-qubit case uses 2 GiB.

| Physical control | Full dimension | Returned states | Independent check |
| --- | ---: | ---: | --- |
| Binary cell | 16 | 3 | Complete NumPy spectrum and ground projector |
| Complex nonuniform fermion | 64 | 4 | Complete NumPy spectrum and ground projector |
| Periodic edge qubits, 2 by 2 | 256 | 8 | Complete spectrum and four-dimensional ground projector |
| Fermion with one allowed iteration | 64 | 0 accepted | Nonconvergence retained and reopened |
| Periodic edge qubits, 3 by 3 | 262,144 | 8 | Independent physical stabilizer construction and rank count |

For the three small successful cases, complete-reference energy differences
are below `9e-15`, random-block action differences below `8e-15`, and ground
projector Frobenius differences below `7.1e-11`. The focused tests additionally
check all action columns, an independent twisted fermion formula, mixed local
dimensions, general local matrices, pairing, mixed parity, reordered factors,
repeated factors, open boundaries, zero and identity operators, and dependent
Hermiticity cancellations. They forbid global column/basis enumeration and
sparse assembly during matrix-free solves. Nonfinite native output is retained
as a failed strict-JSON diagnostic rather than promoted or hidden.

The 18-qubit solve requests `2, 2, 4, 4, 8, 8` states across its six starts.
Its final observed candidate is `q=4`. All four lowest energies agree with
`-18`, and the four returned exterior energies agree with `-14`, to within
`1.57e-13`. The maximum returned residual is `5.87e-10`, and the orthogonality
Frobenius error is `2.56e-14`. The independent control reconstructs the square
edge supports, checks their commutation and their equality to the supplied
physical terms, and obtains rank 8 for each of the X and Z stabilizer families.
This gives a four-dimensional ground space and the first exterior level for
this exact unperturbed finite benchmark. It is not a general spectral-counting
algorithm or a size extrapolation; its reference count was never supplied to
the numerical solver.

The final 18-qubit solve stage takes 52.28 seconds and reopening 0.71 seconds.
All ten C stages take 58.04 seconds, with sampled compute-process-group peak
RSS 1,104,003,072 bytes (about 1.03 GiB). The solver reports 252 block action
calls, 32.29 seconds in those actions, 0.022 seconds of compilation, and
33,554,432 bytes of returned state data. The operator retains 4,608 bytes of
local matrices, plus its small metadata and chunk workspaces. A full complex128
Hamiltonian at this dimension would occupy 1 TiB before solver workspace.

The initial retained run reached a 1,154,318,336-byte group peak, about 7.5%
above the original working-vector proxy. The final proxy includes additional
native-copy and allocator-retention margin: it predicts 1,275,172,864 bytes for
the final block and covers both observed peaks. It is still a planning estimate,
not a portable upper bound; C samples actual group RSS against the declared
allocation. Full-state and iterative-block memory still grow exponentially
with the number of local factors. This benchmark does not qualify 3 by 4 or
4 by 4 full-vector studies, nor the convergence cost of perturbed larger models.

The final frozen source passes **101 focused tests**, covering both D routes
and the affected reference, first-round, physical-input, numerical-program and
study-handoff consumers. Final structural, scientific-reference, boundary-registry,
ledger, scoped privacy and report-link checks pass. Ordinary G0/G1 passes on
the frozen gate source in 253.16 seconds, with maximum RSS 2,934,423,552 bytes
and zero swaps. Its manifest is
`1f2f8a0843c3133f58bd0cc60bb8fd96f7288e681b923ca12dd4834bf53fc318`;
the numerical implementation bytes match the final C run. All consumed source
and input bindings remain unchanged. The final result prose and ledger note
are reviewed after those runs; they do not rewrite the frozen evidence.

C is consumed at its already-qualified source manifest
`1643d8ba00a270ee7dbeb7c06d072e51b35fe5d3cdf8226b87dbd9eece145992`;
the executor implementation hash remains
`4893b8214b9494ac091b556f6a8d74d4cc153623d4a04f67fef2be971de44b8c`.
The reviewed numerical source closure includes the package initializers,
non-test lattice modules, `numerical_input`, `dense_reference`,
`first_round_observables`, `matrix_free`, `low_energy`, and `low_energy_run`.
Its exact path/hash list is retained with the prepared C request. Install the
base requirements and `requirements-numerical.txt` in the numerical runtime.
The default C `first_round_sources` list is not this consumer's source closure.

E can connect reviewed stages invoking
`python -B -m autotqft.realization.low_energy_run solve` with physical input,
explicit options and a fresh output directory, followed by the same module's
`reopen` command. The retained `submit_final.py` gives the exact stage arguments;
`final.collection.json` and `final.scientific-checks.json` bind their results.
The standalone archive is not a drop-in replacement for the existing dense
numerical writer. E retains ownership of that live role, its reopening/admission
policy and plugin lifecycle. No shared role schema, execution backend or
historical numerical artifact is changed here.

The [boundary registry](../../prototype/theory_boundary_registry.json)
classifies the new reopening CLI memory option and low-energy resource stops
as operational controls. The first ordinary gate exposed this missing entry;
the entry was added and the focused registry check and full ordinary gate pass. No numerical
predicate or gate requirement was weakened.

The next D work is to qualify broader physical controls and scalable coverage
policies, measure convergence and resource limits for less favorable spectra,
and support justified F geometry/size studies with explicit empirical versus
indexed evidence requirements. Verified sector reduction, solver checkpoints,
tensor-network approximations and thermodynamic phase inference remain outside
this increment. Concurrent theory was reviewed at `357b27d0` and again at
`ed9e0166` before handoff; the separate Z13
verification and theory worktree are preserved. This consumer reads no category
target and grants no new theory, identity or release authority.
