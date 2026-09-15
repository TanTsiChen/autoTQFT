# Real-symmetric ARPACK and the common adaptive policy

Native campaign: 2026-09-12. Resumed consumer validation: 2026-09-13.

The selected 3x3 speed improvement motivates an optional standard
real-symmetric ARPACK candidate. It does not justify replacing the default
solver. Broad native controls retain incorrect lowest-k returns despite small
residuals. The common policy detects the retained wrong frames in bounded
controls, while requested-window recovery remains incomplete.
General numerical release and a default-policy change remain open.

## Original native denominator

The unchanged 360 normal inputs from five earlier generated cohorts contain
181 represented real-symmetric problems. The other 179 inputs are explicitly
outside this candidate's domain. Each eligible problem uses its original
initial, minimum and maximum requested counts, removing duplicate requests.
This gives 533 requests per basis policy. Original energy/state tolerances,
reference cluster cuts and physical residual requirements are unchanged.

The compact basis is `min(N, max(20, 3*k), configured_maximum)`; the wider
control uses `min(N, max(96, 6*k), configured_maximum)`. Both use SciPy 1.18.0,
`which='SA'`, `tol=0`, 160 native updates and four allocated threads. Native
randomness, including restart/breakdown randomness, is seeded separately from
the starting vector. Generic scalar centering and small-energy units match
the existing consumer; no reference eigenvalue or multiplicity selects them.

| Native allocation | Requests | Energy, subspace and physical pair checks pass | Fail | Reference precision unresolved |
| --- | ---: | ---: | ---: | ---: |
| Compact | 533 | 452 | 43 | 38 |
| Wider | 533 | 487 | 7 | 39 |

These are finite requested-result counts, not estimates of a universal miss
probability. The wider allocation repairs 36 failed requests, but one compact
pass becomes a failure. Six wider failures violate the original physical
residual requirement on large-bandwidth problems. Energy/state agreement alone
would incorrectly credit those requests. Every returned column is reopened
and its physical residual recomputed. All 3,224 source files, totaling
594,723,842 bytes, remain unchanged.

The deterministic C run completes and is collected: 18.05 seconds, peak RSS
223,379,456 bytes. Native action time totals 2.47 seconds for compact and 3.06
seconds for wider allocation; neither number is the cost of the complete
adaptive policy. Operational completion does not change the scientific table.

## An independently confirmed wrong lowest-k return

The retained real spin-1 chain has five sites, dimension 243, nearest-neighbor
exchange coefficients `[-7/8, -3/8, -5/8, -3/8]` and an eleven-dimensional
ground eigenspace at energy `-2.25`. The original wider request with `k=24`,
`ncv=128` and starting seed 196000 misses ground/excited multiplicities. Its
maximum ordered-energy error is about 0.19233, with order-one eigenspace error.
Small residuals do not rescue this result.

Direct dense, CSR and CSR-backed `LinearOperator` calls vary five seeds,
three requested counts and four basis sizes: 180 retained requests, 173 passes
and seven failures. All seven failures occur at `k=24, ncv=128`; the other
declared settings pass. This is not monotonic improvement with a larger basis.
No production Hamiltonian compiler is used in those direct calls.

Independent QuSpin ladder operators reproduce the complete Hamiltonian within
`1.12e-16`. Its complete Hermitian reference has maximum residual `4.70e-15`,
confirms all eleven ground directions, agrees with the original complete
reference and rejects the problematic native frame. This narrows the defect
to the declared native computation and configuration. It does not establish
a failure rate for other ARPACK implementations or versions. In particular,
[SciPy 1.17 changed its ARPACK implementation and RNG interface](https://docs.scipy.org/doc/scipy/release/1.17.0-notes.html);
no earlier-version comparison has been performed.

## Optional consumer and bounded qualification

The small `arpack_solver` boundary requests physical candidates through real
symmetric `eigsh`. It requires float64 action, work and returned arrays,
preserves actual native partial returns and seeds the native RNG. The public
plan checks runtime and allocation availability before execution. Complex
Hermitian requests are refused by this option; existing dedicated Hermitian
routes remain available. SciPy documents the [real/complex dispatch, native
tolerance, update limit and RNG](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.eigsh.html).

`solver="adaptive", native_solver="arpack"` uses the existing independent
starts, expansion, complement checks, applicable interval counts and separate
state-precision assessment. Its basis rule is
`min(max(20, 6*k), subspace_max_basis, N-1)`, with at least two extra Krylov
vectors. Each start has one native call and the original `max_iterations`
allocation. There is no native preconditioner or custom-kernel recovery.
Unused iterative preconditioners are not constructed; references needed for
independent counting remain eligible. Conservative native workspace accounting,
public archives and the existing C source closure include this option.
The integration also removes a borrowed half-dimension cap: ARPACK does not
allocate the block solver's auxiliary orthonormal frame. Its actual requested
count and Krylov basis constraints determine availability; the existing
conservative storage proxy is not a physical-rank restriction. A twelve-state
request in dimension sixteen is checked through public planning and the full
independent reference. Previously available allocations keep their memory
estimates; new requests above half the dimension cap only the storage proxy at
the full dimension, which still bounds the native Krylov basis.

Eighteen short controls contain fourteen applicable normal problems, two
deliberately faulty solvers and two complex exclusions. All fourteen normal
returned frames pass comparison and pair checks; both faulty solvers remain
unresolved without accepted prefixes. Both retained eleven-state ground-space
controls recover that complete multiplet. This is bounded recovery evidence,
not qualification of the complete original 360-input adaptive campaign.

Stronger controls explicitly require all 24 states, so a successful sixteen-state
window cannot end the experiment. Five solver seeds use either initial count 2
or initial count 24, with minimum and maximum both 24. Three declared basis
limits retain all thirty outcomes:

| Basis limit | Initial count | Whole requested frame correct | Eleven-state span supported |
| --- | ---: | ---: | ---: |
| 128 | 2 | 4 / 5 | 3 / 5 |
| 128 | 24 | 3 / 5 | 0 / 5 |
| 96 | 2 | 5 / 5 | 5 / 5 |
| 96 | 24 | 5 / 5 | 0 / 5 |
| 192 | 2 | 5 / 5 | 5 / 5 |
| 192 | 24 | 5 / 5 | 0 / 5 |

The three incorrect frames at limit 128 remain unresolved without accepted
prefixes. Another correct frame lacks adequate independent agreement. The
fixed-initial-window cases lack the expansion evidence required by the current
empirical policy, including thirteen correct full returns. These are distinct
coverage/usefulness limitations. At limit 192 the rule actually chooses 144
native basis vectors for k=24; the table does not claim a native basis of 192.
No supported prefix is wrong. The original failures remain open and the
alternative allocations are diagnostic controls, not a tuned default policy.

A separate QuSpin probe covers spinless and spinful fermions, hard-core bosons,
finite bosons with cutoff 2, spin 1/2, spin 1 and spin 3/2. Real and deliberately
degenerate inputs use dimensions 64, 81 and 256, nontrivial two-dimensional
factor ordering, and the same target-independent 2/8/16 state allocation.
All 224 requested columns pass complete-reference energy, multiplicity,
subspace and physical-pair checks. The same states also pass 384 physical
entropy comparisons, 64 explicitly mixed-parity Schmidt diagnostics and
42 ordered local/global operator products with connected correlations.
Maximum measured discrepancy is `9.95e-14` at the fixed `2e-10` requirement.
All 98 supported prefixes also pass the complete-reference gap, splitting and
subspace checks; whole-request physical-pair qualification passes in every case.
The initial probe misused pre-normalization operator names; its successor also
misread a scalar record as a matrix. Both failures remain retained. The final
assessment reopens the original ED arrays, repairs only those probe consumers
and the cost-field lookup, and leaves all 157 original files unchanged.
No ED rerun, parity projection, fitted phase or tolerance relaxation is used.

The shared qualification helper now optionally accepts the independent H and
the original pair tolerance. Whole-request qualification requires physical
residuals and orthogonality as well as reference agreement. Reference
conditioning cannot excuse a wrong return count or failed physical pair check.
Old reference-only callers and completed reports retain their original scope.
An adversary passes the specified energy/state comparison while failing the
stricter physical residual requirement, exercising this conjunction directly.

## Evidence and remaining work

Evidence lives under external work key `numerical-ed-release-_jba1xca`:
`arpack-complete-cohorts-v3`, `arpack-complete-cohorts-assessment-v1`,
`arpack-degeneracy-diagnostic-v1`, `quspin-arpack-degeneracy-reference-v3`,
`arpack-adaptive-probe-v1` and `quspin-arpack-local-probe-v1` through `v3`.
The forced-request controls are `arpack-requested-multiplet-probe-v1` and `v2`;
`quspin-arpack-prefix-assessment-v1` reopens the seven-space prefix claims.
The broad native C source is `acbcd0a5`; short development probes retain hashes
of their actual numerical sources. Earlier probe and observer failures remain
available alongside their corrections.

Final validation passes 207 affected local Python controls, including thirteen
ARPACK tests, a verified conserved sector and physical-coordinate archive
reopening. The final log is `arpack-consumers-v4.log`. One actual C consumer remains blocked by denied tmux/process
access in the resumed environment; its original failed attempt is retained.
The ordinary G0/G1 run passes the structural checks and preceding consumers,
then stops in the unchanged Julia C4 process-observation test because spawning
`ps` is denied. The complete gate is not passed. The earlier gate invocation
with missing Julia environment and the corrected invocation are both retained.
No process-access check is weakened or replaced with a numerical success flag.
The complete adaptive C driver and five-stage launch are prepared outside the
checkout but have not run. Neither actual persistent execution nor general
candidate qualification receives credit from the bounded synchronous tests.

Finish the common adaptive policy on the complete original real denominator,
compare every previously supported prefix and complete cost, and then run
the actual larger public C paths before deciding a solver-policy replacement.
Original difficult reference directions, finite geometry/scaling evidence and
broader physical modular paths remain separate open work. None of these
finite controls establishes TEE, modular data or a thermodynamic phase.
