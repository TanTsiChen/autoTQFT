# Autonomous numerical research: measurements and experience transfer

This development unit qualifies numerical research choices beyond spectral
summaries, repairs observed public-interface information gaps, and assesses a
scoped transfer of research experience. Individual research agents choose their
own experiments and measurements. The numerical development session prepares
independent references, audits the scientific claims and maintains the tools.
These are separate responsibilities.

Work key: `numerical-autonomy-qualification-iekdhd9y`. The numerical owner has
received full-chain merge `a127c7c8`, preserving numerical delivery `a67af6f2`.
The original shared receiving and prior finite ED qualifications remain closed.
All four roles and independent reviews are complete: thirteen ED runs and
thirty-four measurements. Eleven submitted C jobs are collected; two small A
references ran synchronously. The new local increment is ready for full-chain
receiving. Remote publication and acceptance of this increment are separate.

## Measurement policy and capability boundary

The general evidence/cost workflow already operates through the existing
numerical role, plans, measurements and frozen analysis. There is no additional
stage controller. Scientific prerequisites and incremental cost guide the
choice; the names of observables do not define one mandatory execution order.

| Capability | Qualified implementation and evidence | Remaining scientific boundary |
| --- | --- | --- |
| Candidate manifolds and gaps | Adaptive standard-library ED, physical frames, independent precision/coverage assessments, sector unions and cross-geometry analysis | Finite bands and conditional gap estimates do not determine a thermodynamic GSD or bulk gap. |
| Local and nonlocal physical evidence | Local transition algebras, products/strings, selected coherent states, EE and ES | The physical interpretation depends on support, state, geometry and alternatives. |
| TEE | Finite subtraction from declared regions; independent Schmidt and stabilizer controls, including a nontopological positive finite subtraction | Correlation/region/system scale separation and region/state stability remain necessary for an asymptotic interpretation. |
| MES | Multistart Renyi-2 search, original coefficients, stationarity/direction diagnostics, basis independence and Gram defects, retained-state reuse | Stationary minima are not a global-search proof; finite minima need not be orthogonal or identify anyon sectors. |
| S-related measurements | MES overlaps and explicitly supplied microscopic actions, with orientation, basis, leakage and conditional decomposition | Vacuum, labels, the physical meaning of the action and finite-size errors require evidence. A rotation label does not establish that meaning. |
| Twists and T-related measurements | Conditional relative-twist candidates from an applicable generator word, physical actions and sampled subspace transport | A justified action/path, framing and convergence are required; S-like overlaps alone do not determine self-statistics or T. |
| Parameter response | Discrete Berry transport and periodic determinant-link Chern computation | Sampled integrality does not establish continuum convergence, Hall response or chiral central charge. |
| General microscopic F/R extraction | Not qualified as a general ED consumer | Remains a subsequent scientific/method extension. |

The earlier [measurement](numerical-ed-science-closure-2026-09-14.md),
[periodic](numerical-periodic-ed-qualification-2026-09-14.md) and
[workflow](numerical-cost-workflow-closure-2026-09-15.md) reports retain their
original numerical results and failures. This unit tests actual research use
of those capabilities; it does not repeat every local-space or large-size
qualification.

## Prepared research and independent references

The first two actual roles receive physical Hamiltonians, the same general
research question and finite resource policies. Neither receives target
topological data, a desired verdict or evaluator references. Recognition from
the physical Hamiltonian is allowed. Each has six possible ED runs, an 8 GB
research allocation and a default four-thread job allocation; smaller explicit
job grants remain available. All approximate numerics use binary64 arithmetic.

Study A starts from the square edge-spin star/face Hamiltonian with uniform
X and Z fields 0.06 and 0.04. Study B starts from two decoupled ferromagnetic
Ising layers with exchange 0.5, transverse field 0.35 and zero longitudinal
field. These are evaluator-selected finite research controls, not production
model branches or construction instructions for the lattice proposer.

Independent bit-Pauli assembly agrees exactly with a separate Kronecker
assembly on both initial 256-dimensional Hamiltonians. Full Hermitian
diagonalization checks the complete small spectra and low-energy spans.
For B, complete single-layer eigensystems additionally give the full tensor-sum
spectrum and reference spans at larger total dimensions; the factorization is
checked against the complete small matrix and against every supplied term.
Production ED does not use this model-specific reference.

Independent physical-coordinate actions check products, projected local
witnesses and permutations. Separate Schmidt decompositions check the reported
entropies, selected MES objectives and physical Gram matrices. These checks
qualify the selected finite propositions, including their numerical reference
accuracy; they do not assign a bulk phase.

## Original research outcomes

A completes five ED runs and eleven measurements in 1,421.052 s. Its two 3x3
runs are a reliability/count follow-up at the same instance, not two sizes.
The candidate four-state splitting decreases from approximately 0.015828 on
2x2 to 0.001031 on 3x3. A preserves the unique finite ground level, all competing
prefixes, unresolved larger-window indexing and the distinction between a
fixed-width rectangle and growth in both directions.

A autonomously uses MES and microscopic rotation. The first 24-start,
1e-11-optimizer-tolerance search produces no complete basis. A separately
declared 48-start, 1e-8 search produces repeated finite minima; it does not
claim success at the original tolerance or change the double arithmetic.
The MES Gram defect decreases from about 0.004079 on 2x2 to 0.000273 on 3x3,
but remains resolved. Both MES-frame rotations fail the original unitarity/
orthogonality checks. A rotation measured in the original orthonormal Ritz
frame distinguishes physical span leakage from MES nonorthogonality. The role
keeps S-like finite overlaps separate from accepted modular data and unmeasured
twists, and does not advertise an asymptotic TEE from microscopic cuts.

B's baseline completes four ED runs and eight measurements in 1,383.371 s.
It identifies a locally distinguishable tunneling quartet, with local witness
deviation about 0.984 across the selected geometries. It compares symmetric
states with an explicitly measured magnetized coherent branch, preserving the
branch's energy spread and finite ground-state distinction. Spatial entropy
changes from about 1.3815 to 0.00275 nats, while the interlayer cut remains
essentially a product. A prospectively selected longitudinal-field control
supports the magnetic interpretation. The role explains why additional MES or
modular measurements would not repair a locally distinguishable magnetic span.
This is a justified measurement choice, not an incomplete compulsory bundle.

Independent audits of all five A and four baseline-B runs and the nineteen
measurements pass at their declared scopes. Larger A frames receive independent
physical residual checks, not a newly computed complete spectrum. The original
agent coverage flags remain unchanged when the evaluator supplies additional
finite reference evidence.

## Observed implementation and information corrections

The physical-action kernel uses a gather convention: destination factor `i`
receives source factor `order[i]`. Its public schema and research-role guide did
not state that direction explicitly. A's original requests describe geometric
old-to-new rotation maps, while their arrays execute the inverse permutation.
The raw matrices are correct for those arrays; direction/cycle interpretations
need correction. In a subspace where the action equals its inverse, comparing
matrix values cannot reveal this mistake.

The public action schema and numerical role now specify the direction and
listed-order ket application. New mapping-class and endpoint-action transport
results retain `action_convention`. No permutation arithmetic, physical matrix,
solver or historical result is changed. A three-cycle public control explicitly
distinguishes the action from its inverse and reopens both original results.

An actual rejected plan also exposed an uninformative aggregate count error.
The unchanged condition `initial_count <= minimum_count <= max_count` now
reports the violated ordering and supplied values. Nonfinite tolerances name
their field. No allocation is relaxed and no solver parameter is silently
changed.

The design's older attribution of algorithm-policy qualification to the
numerical agent is corrected to the numerical-method development session.
Research improvement concerns physical judgments and subsequent choices.
The operative research workflow remains in the existing role; no controller,
automatic rule accumulator or code-promotion mechanism is added.

## Experience transfer and corrected-interface receiving

Before reading baseline-B's interpretation, the developer freezes the original
A analysis, its physical input and an A-only independent review. The packet
includes the direction correction and original scientific limitations, without
any B result or answer. B-experience receives the same physical input, policy,
research question and `source-01` runtime as B-baseline; only the explicitly
registered earlier-study resource differs. This is one scoped comparison,
not a population-level or causal improvement claim.

A separate informed continuation uses corrected `source-02`, all original A
history and a zero-new-ED allocation to audit physical-action conventions.
Its results remain separate from the matched B pair.

B-experience completes four ED runs and seven measurements in 1,012.363 s.
Its recorded tool calls read three pages of the selected earlier-study
resource. It preserves that exposure and tests the present magnetic mechanism
instead of copying A's MES/rotation route. From the measured local matrix and
tunneling gap, it prospectively predicts the small-field single-layer gap
about 0.0792, total quartet splitting about 0.1584 and magnetization about
0.978. Complete ED gives 0.0792153, 0.158431 and 0.977687. Equal-cut ground-state
EE falls from 1.381517 to 0.044315 nats. These changed-field states differ from
baseline-B's coherent branch; their entropy values must not be equated.

Both B roles reach useful, appropriately limited conclusions. Baseline-B also
selected a prospective magnetic-field control. Thus this pair does not
establish a scientific gain attributable to experience. The informed role's
shorter total duration and one fewer measurement are observations, not an
efficiency claim: its 3x3 numerical computation takes 187.596 s versus
179.244 s, with different selected widths, tighter accuracy and two rather
than four job threads. It retains four default LOBPCG failures and four
successful standard GD recoveries, whereas the baseline selects GD directly.
No failed diagnostic state is adopted. Independent tensor-sum references agree
with every returned large-B energy to 1.98e-11 in the baseline and 7.82e-14
in the informed arm; the respective first-four span errors are 1.83e-11 and
1.43e-12. The original scientific coverage assessments remain unchanged.

A's informed continuation completes eight measurements in 846.436 s, with
zero ED runs or new MES searches. It corrects the geometric direction, exactly
reproduces historical overlaps, then explicitly compares opposite rotations
in the same original frames. Their low-band matrices agree within about
3.1e-15 in Frobenius norm, so the role does not use that agreement to validate
orientation. It checks the full-space half-turn before projection and finds
that the retained band represents it approximately as identity.

The role then chooses a direction-sensitive local-operator control. In the
2x2 physical ordering, counterclockwise rotation takes site 0 to site 1,
whereas clockwise rotation takes it to site 5. The full word
`X_1 R X_0 R^-1` acts as identity; reversing the rotation gives `X_1 X_5`.
Projected identity leakage is 2.68e-15; the other word has leakage about
1.99998. Direct registered products reproduce both matrices. Independent
physical bit actions verify all eight measurements and both geometric maps.
This is a correctly interpreted operator-placement diagnostic, not an anyon
braid or a new physical T measurement. Original MES Gram failures and all
finite spectral limitations remain visible.

## Validation, delivery and next work

The focused numerical/observable suites pass 109 tests in 14.665 s; shared
historical consumers and detached C source closure pass another 70 tests in
9.100 s. Corrected frozen `source-02` passes all sixteen DSH composition
controls and ordinary G0/G1 in 252.497 s. The TypeScript build and actual-host
schema admission pass. Independent physical/reference audits pass all
thirteen computed runs and thirty-four measurements at the scopes above.
Original research, rejected requests, failed native attempts and unqualified
measurement results remain retained.

Retained evidence under the work key:

- `source-01-manifest.json` and `source-02-manifest.json`: original matched
  runtime and separately corrected runtime, with original patches/builds.
- `research/<label>/study/attempt-01/receiving.json`: completed role outcome;
  labels are `a`, `b-baseline`, `b-experience` and `a-conventions`.
- Each role's `role-01/numerical/analysis.json`, measurements, original frames
  and `role-01/session/`: the actual scientific output and recorded choices.
- `analysis/review-<label>/report.json` and retained evaluator source copies:
  independent finite-reference/measurement checks.
- `analysis/transfer-experience-packet.json` and
  `analysis/research-qualification-review.json`: frozen A-only experience,
  matched-input verification, actual exposure and interpretation assessment.
- `checks/affected-current.log`, `checks/numerical-read-consumers-source02.log`
  and `checks/read-checks-source02-terminal.json`: affected-code qualification.

The five developer tasks are closed for this increment: shared synchronization,
targeted autonomous study qualification, observed-defect repair, experience
assessment and tested local delivery. The full-chain owner advanced its
separate construction work to `0300b993` during these studies; this increment
is based on `a127c7c8` and does not claim combined receiving of that later head.
The changes add no solver, numerical algorithm, observable kind, stage
controller or automatic instruction accumulator.

The next scientific work is consequential follow-up on useful candidates:
distinguish finite alternatives, grow both circumferences and regions when
that answers the question, and establish applicable microscopic operations
before interpreting statistics. Retained-frame reassessment may offer a
future cost improvement: A's larger count allowance required a fresh ED run,
but that run also tightened state accuracy, so its whole cost is not shown
to be redundant. Universal phase identification, general physical T and
microscopic F/R extraction remain outside the present qualified capability.
