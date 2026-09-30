# Numerical reliability receiving and native-state diagnosis

This unit follows the contributor-experience review and its ordered numerical
plan. Executable source is `d497d1a2`, on numerical `a10e0f1f`. Existing source,
runtime, original Hu states and independent references are reused. Numerical
processes receive four-thread environments before library initialization;
the actual research role uses the existing C executor and a 32 GB local pool.
Evidence is under `WORK/numerical-reliability-transfer-97qcke9a`.

## Resource-estimate receiving

The numerical branch receives the scoped `ec00a578` / `ad9f7c27` changes:
optional exact charge counting has a cheap computational-cost check and a
conservative fallback; connection and job requests preserve optional explicit
ceilings instead of freezing temporary pool capacity; ED/MPS comparison checks
its explicit coordinate scope before deserializing states. Numerical estimates
remain requirement forecasts for concurrent execution, not scientific refusal
or termination rules. No queue, controller, solver or physical contract is added.

Ten targeted controls pass in 6.028 seconds, including actual tiny execution,
waiting/reconnection, native measurement and the numerical branch's retained
complex-action comparison. All 422 joined affected tests pass in 188.201
seconds. Five original studies reopen 781 files and 35 jobs, including the
original failure, without new solves, physical-state loads, runtime queries or
changes to recorded evidence.

## Standard native DMRG diagnosis

The question is whether the retained Krylov reconstruction warning comes from
the adapter, inaccurate Hamiltonian action, too little cached basis, or the
standard solver's finite-precision behavior. It is not a request to develop
another eigensolver or to complete the checkerboard phase study.

Source inspection follows the concrete TeNPy 1.1.1 `LanczosGroundState`
constructor, iteration and reconstruction, not just its base constructor.
The subclass honors `N_cache`; a preliminary suspicion that native caching
ignored the requested value is disproved by executable controls. The existing
memory estimate needs no correction for that suspicion.

A complete 66-dimensional sector of the Hu checkerboard Hamiltonian checks
the standard local Lanczos call against SciPy Hermitian full diagonalization.
Both selected cache settings reproduce the ground energy at rounding level;
residuals are 1.59e-12 and 6.59e-15, with ground-subspace distances 1.14e-13
and 3.17e-14. Separate real/complex small-matrix controls show that better
Krylov orthogonality alone does not guarantee a smaller returned residual.

Two matched continuations use the original checkerboard 4x4, N=4 model,
chi192, the same retained start and the same three exclusions. Only the native
cache changes from 100 to 200 with `N_max=200`, `reortho=True`. Both request
two maximum/minimum sweeps; this native convention returns three sweep rows.
The earlier, less accurate start produces no warning in either variant and
nearly identical physical states. Increasing cache alone demonstrates no useful
improvement on that input.

Starting instead from the original completed fourth candidate reproduces one
identical warning in both cache variants. The reconstruction norm is 1.08051;
only ten basis vectors are present, so neither cache limit is active. The
measured basis Gram defect is 2.97849 while sampled Hermiticity differences are
2.75e-16 relative to the action scale. This local failure is not evidence of
a non-Hermitian physical Hamiltonian.

The warning-bearing effective problem has ambient dimension 16 and only six
stored charge-sector coordinates. Direct standard native full diagonalization
of that same problem returns energy -1416.13977174515 and residual 1.25e-12.
Forced Lanczos reports a Ritz energy -1455.70008288801, while its returned
vector has expectation -1386.47142704104 and residual 202.50. These are shifted
local energies, not physical many-body energies. This is an observed incorrect
local eigensolver result, not an insufficient requested state count or merely
unverified coverage.

The existing TeNPy `diag_method="default"` selects Hermitian dense ED for
small effective problems and Lanczos above its native crossover. A matched
continuation changing only this option removes the warning and the transient
canonical/energy-truncation anomaly. The final states agree to 2.72e-11 in
phase-aligned norm. Independent original-coordinate receiving finds physical
residual 4.93e-7 and distance 1.44e-7 to the retained selected ED q4 span in
both runs. Final physical energies agree with direct Hamiltonian action within
1.11e-12. The native stability flag remains false; neither that selected ED
span nor a variational candidate becomes a complete ground-manifold certificate.

The result supports the already existing native default, not a new solver,
hardcoded bond schedule or universal cure for every native warning. Explicit
forced-Lanczos experiments retain their diagnostics. A warning requires checking
the actual returned physical state and observables; its absence also does not
certify convergence. Larger local solves still need their own measured accuracy.
No production eigensolver or DMRG parameter default is changed by this diagnosis.
After the actual role finishes, the existing public `diag_method` schema gains
a description of these native choices. This is option documentation, not an
enforced solver policy or another research instruction.

One developer probe failed while serializing a NumPy shape integer after its
native solve. The failed log and resulting state are retained separately; the
corrected probe changes only its logging conversion. It is not a production
failure, native failure or scientific negative.

## Physical-interpretation consumer

The original non-self-dual C4 consumer is rerun on the joined source. All four
current physical profiles still correctly refuse their unsupported domains.
The exact complex convention checks and both explicit-frame and contracted-
Gram numerical controls pass, retaining vacuum and framing ambiguity.
The [existing handoff](numerical-non-self-dual-interpretation-handoff-2026-09-21.md)
remains the required cross-owner delivery: extend the public physical
interpretation after theory co-review. A numerical-private category oracle or
deleting a self-duality predicate is not a substitute. This does not block
blind numerical research.

## Actual scientific role and local closeout

The fresh ordinary numerical role receives Hu's unchanged checkerboard
hard-core-boson Hamiltonian with its initial 2x4 geometry changed to a cylinder,
at one particle per eight physical sites. No prior study, target state count,
topological matrix or desired phase answer is supplied. It independently
chooses experiments and measurements through the existing tools. The native
DMRG diagnosis above is not supplied to this role. This tests a consequential
decision on changed physical input, not causal learning from that diagnosis.
The prospective qualification allows four solves and 32 GB, without prescribing
their methods or sizes. Four is this experiment's allowance, not a new
production research limit.

| Chosen experiment | Actual result and scope |
| --- | --- |
| 2x4 cylinder, N=2, dimension 120 | Complete selected-number-sector ED; unique finite lowest state and a boundary-sensitive density profile. |
| 2x4 torus, N=2, dimension 120 | Complete selected-sector ED; compare the changed boundary before extrapolating a multiplicity. |
| 3x4 torus, N=3, dimension 2,024 | Complete selected-sector ED; test the short cycle and competing low-energy prefixes. |
| 4x4 torus, N=4, dimension 35,960 | Existing sparse robust solver, initial 24 / maximum 64 states, two independent starts. It reuses 24 vectors when expanding to 48 and ends at 48, retaining unresolved lowest-index coverage. |

The role chooses complete small ED because it supplies several states and
selected-sector references at low cost. It selects sparse ED for 4x4 instead
of a roughly 250 GB full diagonalization or unqualified multiple DMRG
candidates. It requests four threads, tolerance 1e-10, subspace tolerance
1e-7 and four exterior levels. The four native attempts return 24, 24, 48
and 48 eigenpairs, taking 175.777, 184.977, 325.988 and 476.509 seconds.
Matching returned pairs is kept distinct from lowest-index coverage.

Its initial 2 GB memory prior does not restrict the science. After the complete
configured adaptive-path forecast is 13.837 GB, the role submits a 16 GB
reservation within the 32 GB pool. Actual sampled peak is 6.168 GB; elapsed
time is 1,169.573 seconds. C continues past the 900-second walltime estimate.
The role reviews initialization and subsequent numerical output, allows the
still-progressing independent solve to finish, and collects all four jobs.
No pool edit, forced intervention or new scheduler is needed.

Five measurements and four analyses address physical discrimination. The
q4 torus splitting/exterior-gap ratios are approximately 0.146, 0.0705 and
0.437: isolation does not improve monotonically. Complete local-algebra
witnesses on the same onsite/bond supports decrease substantially with width,
so the role also refuses to equate finite local distinguishability with
exclusion of intrinsic order. A finite density-channel screen keeps pure-state
and P/q statistics, raw and connected Fourier sums distinct; it is an auxiliary
competing-order diagnostic, not an added TQFT datum or mandatory workflow step.
The role separates cylinder and torus families, observes that every torus has
Ly=4, and makes no two-dimensional scaling fit.

It stops with a useful finite candidate and explicit uncertainty: no physical
GSD, bulk gap, TEE, S/T or phase is established. It defers expensive topological
extraction because the candidate coverage and physical limits remain
unresolved, while proposing a coverage check and changed-width inquiry if
further effort is scientifically justified. All four allowed solves are used;
this episode does not establish stopping behavior with unlimited effort.
It is not a fresh DMRG-autonomy test; earlier retained MPS qualifications keep
their original scopes.

The launcher completes in 2,008.075 seconds. Its manifest records 107 tool
calls, including the expected denied canary. Four ordinary requests are
refused and corrected: a short charge list, operator spelling, a guessed
non-line log cursor and an absent JSON field. An operational review initially
reports precise facts not safely available in its truncated display. The role
explicitly retracts those details and bases its final account on retained
terminal records. This failure and correction remain in the original
transcript; the episode does not establish error-free monitoring. No new
instruction, progress controller or retrieval framework is added for it.

Independent receiving uses the original Hamiltonian, saved physical coordinates
and returned vectors, with no new eigensolve. Sampled literal columns agree
exactly with the compiled actions. Full-sector residual maxima are below
6.79e-14; the 48 returned 4x4 pairs have maximum residual 9.96e-11 and
orthogonality error 7.23e-14. This confirms returned-pair accuracy, not ordered
lowest-index coverage. All 30 local witness/prefix records agree with
independent operator application within 2.12e-14. All 328 density products and
both 13-momentum Fourier analyses agree with independently evaluated saved
occupation probabilities within 6.67e-16. All 46 public evidence files reopen.

## Qualification, self-review and lifecycle

The joined implementation passes all 422 affected controls and ordinary G0/G1
on `d497d1a2`; G0/G1 takes 464.272 seconds. Original-study receiving preserves
781 files and 35 jobs. The later `diag_method` wording changes neither schema
acceptance nor native behavior; targeted native option checks and public
schema/evidence reads cover that documentation-only increment.

The ordered numerical unit is complete locally: receive the demonstrated
estimate fixes, resolve the native-warning hypothesis with matched actual
states, qualify a fresh useful scientific decision, check the shared semantic
handoff and close source/evidence/lifecycle. Standard libraries and existing
owners suffice. No new eigensolver, model-specific policy, state format,
binding framework or research controller is introduced. The shared
non-self-dual physical interpretation remains explicitly open for theory
co-review. Broader phase identification, full spectral guarantees and causal
agent improvement are not release claims.

Only creator-owned duplicate input staging and the completed disposable role
home are retired: 929,533 bytes. All 384 protected study/job files remain
byte-identical. Public reopening and all 13 generated report links pass after
cleanup with eigensolving and physical-state loading disabled. Compute and
passive observer have exited. Original Hu states, scientific negatives, the
failed diagnostic probe, canonical role transcript, C jobs and source/runtime
dependencies remain readable or Git-recoverable. No source checkout or runtime
is copied for this unit. Publication and full-chain receiving remain separate.

Retained evidence in the work directory includes `qualification-result.json`,
`gate-result.json`, the `native-*-control` scripts/logs/records,
`interpretation-probe.json`, `role-preparation.json`, the retained numerical run,
`role-pool`, `role-receiving.json`, `role-correlation-receiving.json`,
`role-transcript-review.json`, `role-report.md` and `lifecycle.json`.
