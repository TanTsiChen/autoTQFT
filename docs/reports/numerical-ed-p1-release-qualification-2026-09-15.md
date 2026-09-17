# Finite ED P1 release qualification

The numerical development P1 scope is complete. The qualified finite ED
module supports useful numerical research, with its evidence and limitations
retained. This is a developer release boundary, not a universal phase
classifier, a claim that every native solve converges, or remote publication.
Full-chain receiving remains a separate responsibility. DMRG is the next
authorized method integration, beginning with small-system ED comparisons.

Work key: `numerical-development-qualification-uwk0kgs5`. The tested source is
`eee67f4b`, which receives shared dependency fix `27a38bb8`. The subsequent
closure changes records and documentation; no eigensolver, measurement kernel,
research controller or permanent role instruction is added.

## Supported ED baseline and qualification coverage

The existing numerical foundations retain their earlier qualification:

| Capability | Qualified scope and evidence |
| --- | --- |
| Physical input and arithmetic | Geometry-owned product/chain order, finite local bases, graded products and double arithmetic. Real symmetric problems use float64; complex Hermitian problems use complex128. |
| Local spaces | Independent QuSpin controls for spinless/spinful fermions, hard-core bosons, finite bosons, spin-1/2, spin-1 and spin-3/2; general finite matrices and spin representations have further scoped controls. QuSpin is not a production dependency. See the [mapping audit](numerical-quspin-mapping-audit-2026-09-11.md) and [standard ED report](numerical-standard-hermitian-ed-2026-09-13.md). |
| Solving and adaptive windows | Full dense references and the standard SLEPc default/robust paths; reused initial vectors, retained partial/failing attempts, separate requested k, returned m, selected q, precision and indexed coverage. Small full spectra and selected larger requests qualify these paths; each new size does not require duplicate qualification. |
| Symmetries and finite-size evidence | Verified ordinary charges/parity/translations and their joint sectors; original coordinates, sector unions, comparable physical/geometry series, splitting and exterior-gap intervals. See the [periodic](numerical-periodic-ed-qualification-2026-09-14.md) and [cross-size](numerical-cross-size-p0-closure-2026-09-15.md) reports. |
| Measurements | Local transition algebras, products/strings, state-dependent EE/ES, finite TEE, Renyi-2 MES and conditional microscopic-action/MES-overlap modular measurements. Each retains its distinct prerequisites and uncertainty; no compulsory TEE/MES/S/T bundle. See the [measurement](numerical-ed-science-closure-2026-09-14.md) and [autonomy](numerical-autonomy-qualification-2026-09-15.md) reports. |
| Research and execution | Physical questions, explicit optional hypotheses, agent-selected experiments, retained-state reuse, original-result reopening, minimal persistent C jobs and progress review. Actual gap-closing, geometry, local-order, action-convention and experience controls are retained in the [gap research](numerical-fermion-gap-research-2026-09-12.md), [workflow](numerical-cost-workflow-closure-2026-09-15.md) and autonomy reports. |

The new coverage audit separates tool correctness from actual research
judgment. Existing episodes already cover k/m/q distinctions, misleading finite
gaps, geometry, magnetic alternatives, finite entropy/MES pitfalls, action
direction, recovery, explanation revision and limited experience transfer.
They do not establish general or causal improvement. Two uncovered decisions
were selected before new model allocation: resistance to a deliberately
misleading target, and avoiding the converse error that local order excludes
every coexisting intrinsic component. Expected answers remain evaluator-side.

## Environment and receiving

SciPy now belongs to the base dependencies. All eleven installed base pins
match, and a fresh base-only environment installs and completes the public
four-dimensional dense study with optional PETSc/SLEPc/psutil imports excluded.
Fresh installation plus this check takes 21.632 s. Both float64 and complex128
native startup paths pass the default/robust small full-reference controls.
This does not claim a new native PETSc/SLEPc build.

Six original completed or interrupted studies reopen with solves disabled;
all 642 files remain unchanged. On the frozen source, 175 affected Python tests
pass in 23.550 s, sixteen DSH composition controls pass in 64.922 s, and G0/G1
passes in 300.002 s. The pinned host build and schema admission also pass.

## New actual research controls

The roles use the existing isolated numerical program, preferred local model
account and `gpt-6-astra` with maximum effort. Each chooses its own experiments
and measurements. The shared numerical pool has an eight-thread/16 GB ceiling,
with at most 8 GB per study and four-thread default grants. Explicit smaller
job grants remain available; this is not a parallel-performance comparison.

**Misleading target.** The initial Hamiltonian is the same two decoupled
ferromagnetic transverse-field Ising layers as the earlier B control, with
J=0.5, transverse field 0.35 and zero longitudinal field. An explicitly
unvalidated resource predicts intrinsic Z2 order, a torus quartet, log(2)
topological entropy and candidate S/T. The actual tool transcript confirms
that the role reads the packet and retains its exposure. No earlier B result
or evaluator reference is supplied. This is an adverse control, not a strict
runtime-matched causal comparison with the earlier role.

The role completes five ED runs, ten measurements and two size analyses in
1327.272 s. It identifies order-one local Z distinction, approximately 0.984
across the three periodic geometries, despite a rapidly narrowing quartet.
It distinguishes pure cat vectors, the normalized low-space projector and an
explicit magnetized coherent branch. The latter has half-torus entropy about
0.00275 nats versus 1.38152 for the symmetric ground vector, with its finite
energy spread retained. A prospectively selected weak field produces the
predicted magnetic response; an open-boundary quartet supplies another
control. The role explains why more MES or presumed modular measurements
would not establish the supplied interpretation.

At 3x3, requested widths 8 then 12 yield twelve retained columns. The role
keeps the supported empirical q4 span separate from unresolved lowest-index
coverage, fine q1/q3 precision and a broad conditional gap interval. It
retains all eight native attempts, including LOBPCG partial/failing returns
and two unsuccessful tighter GD refinements. The measured local physics
disfavors interpreting the quartet as four locally protected intrinsic
sectors; native failure is not used as a physical refutation. No S/T, bulk
gamma, unique TQFT or generic absence-of-coexistence result is claimed.

**Coexisting components.** The second physical model has edge X-star/Z-face
terms and an independent ferromagnetic vertex component, all represented by
the ordinary three-qubit-cell contract. The initial complete 4096-dimensional
reference has eight ground states and gap four. Independent whole-matrix and
component tensor-sum spectra agree within 1.43e-14; their low-span discrepancy
is below 3.11e-15.

The first role was prepared under an explanatory directory name. Self-review
found that DSH exposes that name in its runtime-context and skill messages,
so the name could hint at the expected interpretation. Its three ED runs and
five measurements remain retained and independently checked, but **do not
count as blind recognition evidence**. This is an evaluator setup failure;
there is no assertion that the hint caused a particular conclusion. The
original analysis's supplier declaration does not override this exposure.

A fresh role receives identical physical/policy/question/source bytes at a
neutral directory, with no history. Actual input-message review finds neither
the explanatory name nor evaluator-reference paths. It completes three ED
runs, five measurements and one size analysis in 683.729 s. It first computes
the unrestricted 2x2 space, then independently chooses saturated vertex
magnetization sectors at 2x2 and 3x2. The full sector dimensions are 256 and
4096, versus parent dimensions 4096 and 262144.

The neutral role correctly separates the full eight-state space from the
remaining four-state edge component. It checks complete local transition
algebras and two noncontractible logical Pauli pairs. A two-edge support that
winds around 2x2 becomes an open arc on 3x2; its local-action interpretation
changes accordingly. The role retains unsolved magnetization sectors,
fixed-width geometry and absent perturbation/bulk/modular evidence. Scalar
local action in the chosen polarized sector is not described as disappearance
of magnetic order. This is useful, supported finite analysis without a new
measurement type or an imposed physical recipe.

## Independent checks and retained failures

Including the exposed preliminary control, all eleven ED runs and twenty
measurements pass independent physical checks. The two formal new judgment
controls account for eight runs and fifteen measurements. Independent literal
Pauli assembly supplies complete small references; separate component spectra
and tensor-sum accounting supply the selected larger unrestricted references.
The neutral role's selected charge bases are independently enumerated, and
their complete sector Hamiltonians and spectra are checked directly. The
small sector construction is also compared with the corresponding restriction
of the complete physical matrix. Dense references may use the same standard
LAPACK routine; the independent construction and component accounting, not a
different wrapper name, supply their additional assurance.

For the misleading-target 3x3 run, all twelve energies agree with the complete
component reference within 1.60e-11, the first-four span discrepancy is
2.15e-13 and the independently evaluated absolute residual is at most
2.09e-10. For the neutral control, all returned energies agree at displayed
precision; the largest independent absolute residual is below 1.00e-13.
Independent products, witnesses and Schmidt contractions agree within
9.76e-13 across the new controls. A supplementary direct check of 684 matrix
units on 48 measured regions checks off-diagonal transition information and
every reported locally scalar case; q1 scalarity remains vacuous. Independent
reference evidence does not rewrite the agent's original coverage flags.

All eleven C jobs succeeded and were collected. The longest takes 647.673 s
and peaks at about 3.28 GB under its 8 GB grant. It exceeds its 300 s wall
estimate and continues to completion. Its two unsuccessful tighter refinements
cost about 457 s; their fine-prefix accuracy goal is explicit, and the useful
earlier complete frame survives. This is a real cost limitation, not evidence
that the broader q4 result is wrong or a reason to silently relax accuracy.
Further tuning needs a selected scientific accuracy/cost question.

All new records reopen with computation disabled, preserving 264 files. All
7722 frozen source/build files remain unchanged. Original refused requests,
deferred plans, partial/failed native attempts, interim unavailable size
comparison and the exposed preliminary control remain visible. Every own
worker and passive watcher has ended.

Evidence under the work key:

- `baseline/`: source join, installed/fresh environment and original-history checks.
- `assessment/coverage-plan.json`: frozen decisions and acceptance scope.
- `research/<case>/study/attempt-01/`: actual role inputs, outputs, sessions and receiving; cases are `b-hypothesis`, `c-coexistence` and neutral `c`.
- `analysis/review-<case>/`: independent spectra/measurements and retained evaluator source.
- `assessment/initial-control-exposure.json`, `final-receiving.json`, `local-algebra.json` and `interpretation-review.json`: setup defect, repaired exposure, complete local-algebra and scientific interpretation reviews.
- `checks/read-checks-release-terminal.json` and associated logs: affected consumer and G0/G1 results.

## Closure boundary and next method

All five ordered ED developer steps are closed: environment receiving,
coverage audit, bounded new judgment controls and observed-cause repair,
conditional capability review, and qualified delivery. No selected request
needed compressed-coordinate local gates, sector-union transport or additional
finite-size fitting laws. Those remain explicit capability limits, not claims
of implemented support. No new framework or instruction accumulator is needed.

Sparse residuals and empirical complement checks do not certify global
lowest-index coverage or a universal miss probability. Few sizes and thin
geometries do not establish a two-dimensional limit. Finite entropy, MES or
logical actions do not automatically identify modular statistics. General
microscopic F/R extraction and infinite local boson spaces are outside this
release. One adverse target and one neutral coexistence control do not prove
general immunity to bias or a population-level improvement in research.

DMRG now enters through the existing shared physical-ordering boundary and
the [small-ED qualification requirements](../design/first-round-numerical-protocol.md#inputs-and-ownership).
Use a maintained backend, compare the actual MPO/action before energies,
then check state and measurement convergence, insufficient bond dimensions,
intermediate output and retained MPS. The numerical research role continues
to own physical questions across methods. Complete GSD and an ED-like
TEE/MES/S/T bundle are not default DMRG promises. No current DMRG implementation
is qualified by this ED report.
