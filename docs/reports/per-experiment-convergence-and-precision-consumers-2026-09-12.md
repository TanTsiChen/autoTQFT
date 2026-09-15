# Per-experiment convergence and precision consumers, 2026-09-12

The public numerical agent can now tighten a single experiment's convergence
requirement without changing its study. The original difficult qutrit control
exercises that option and confirms that measurement consumers retain unresolved
source precision. Its four strict whole-request eigenspace comparisons still
fail. This is a qualified interface and uncertainty-propagation increment,
not resolution of the original forward-accuracy requirement.

## Minimal interface change

Commit `ae4ad02e` adds optional `quality_tolerance` to the existing `plan`
operation. It can equal or tighten the study requirement; a weaker threshold
is refused before creating a plan. Dense, iterative and complete-sector runs
consume the frozen experiment value. Restoring a plan checks the study bound
and its native solver tolerance, including conflicting-value controls. The
study defaults and previous plans remain unchanged. No new planning stage or
measurement wrapper is introduced.

Convergence tolerance does not change arithmetic precision. Hamiltonian,
state, search and observation arithmetic remains float64 or complex128 as
required by the represented Hermitian action. Existing native methods,
adaptive-window parameters and reference comparisons are unchanged.

## Same-Hamiltonian public control

The frozen source uses the original six-site qutrit-clock case, seed 52001,
at dimension 729. Four ordinary public sparse plans compare the existing
LOBPCG-based adaptive path and PRIMME at pair tolerances 1e-8 and 1e-12. All
retain the original initial/minimum/maximum window of 2/8/24, 160-iteration
parameter, 128-vector basis limit, seed, four-thread setting and memory
allowance. The study still requires 1e-8. Complete reference data enters only
the post-freeze developer assessment, not the public task or solver.

| Native path | Pair tolerance | Returned columns | Maximum strict subspace error | Public run plus measurements (s) |
| --- | ---: | ---: | ---: | ---: |
| LOBPCG with existing adaptive recovery | 1e-8 | 16 | 0.829968 | 2.048 |
| PRIMME | 1e-8 | 16 | 0.00255936 | 2.151 |
| LOBPCG with existing adaptive recovery | 1e-12 | 24 | 0.00216239 | 4.038 |
| PRIMME | 1e-12 | 16 | 0.00361183 | 2.019 |

These comparisons use the original independent tensor reference, the original
1e-5 forward-subspace requirement and the original approximately 9.72e-14
cluster threshold. All four strict comparisons fail. Maximum energy errors
are 4.38e-13 or smaller, illustrating that energy agreement alone does not
establish the fine eigendirections. Tightening the native tolerance improves
the first path substantially, but does not meet the original forward error;
PRIMME's forward error is not monotonic in its requested tolerance.

The existing reference-only residual/separation assessment reports unresolved
reference precision for the fine directions in all four comparisons. It is
an estimated conditioning diagnostic, not permission to widen clusters,
relax the comparison, discard the failure or declare the eigensolver correct.
Lower, isolated prefixes have separately supported precision. In particular,
q=3 is supported in all four runs; q=16 remains unresolved. The tighter
LOBPCG run returns 24 columns, so its unresolved q=16 is an interior cutoff
with actual exterior levels present. Missing exterior data alone does not
explain its failed precision assessment.

## Observation controls

Each run makes four public observations: identity-path transport for q=3 and
q=16, finite Kitaev-Preskill entropy combinations on q=16 columns, and an
ordered six-site operator word on those same columns. Compilation and solving
are disabled during these sixteen measurements.

All eight identity holonomies agree with the appropriate identity matrix to
Frobenius error below 2.05e-14. The q=3 results retain conditional source-state
support, while all four q=16 results explicitly retain unresolved source
precision. Perfect overlap and unitary transport therefore do not promote
an unresolved span into a qualified low-energy manifold.

The entropy combinations and global products remain legitimate mathematical
observations of the selected numerical columns. Each binds the original
spectral evidence. The entropy result supplies no thermodynamic gamma, state
trace-distance assumption or invented state-error allowance. It does not
become physical TEE merely because the arithmetic returned a value.

All four runs, sixteen observations and four original strict failures remain
retained. The complete developer control takes 10.53 seconds and preserves
all 53 research files. It is a scripted public-interface experiment, not an
autonomous numerical-agent research result.

## Receiving and evidence

The source increment passes 92 affected Python tests, including actual C
submission, reconnect and collection with a stricter per-plan tolerance.
Isolated current receiving commit `933e3010`, based on full-chain `639b59f6`
and the preceding numerical deliveries, passes its own 92 Python tests,
TypeScript build, all 55 DSH tests and ordinary G0/G1. Its scripted numerical
agent fixture exercises the new public option.

The current receiver also reopens nine completed studies in 11.68 seconds
with solvers, Hamiltonian compilation and array loading disabled. All 1,986
files remain unchanged, including the new precision control, complete-sector
unions, interacting paths, blind continuation and both larger 4x4 C studies.
This receiving branch is an isolated qualification; it does not change the
independently owned full-chain development branch.

Work key `numerical-ed-release-_jba1xca` retains the frozen source, original
failures, public experiment, independent comparisons, gate logs and historical
reopen assessment. The public experiment driver SHA-256 is
`34e7640f14c2ac981036ed32f51f20b5d8e6792d4af8a996e031f941521a456c`.

The strict fine-direction accuracy obligation remains open. Continue physical
paths beyond known rotations, independent reference qualification and broader
modular and autonomous-research controls. Neither this interface correction
nor honest uncertainty propagation establishes general numerical release.
