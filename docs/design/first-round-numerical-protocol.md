# Numerical research and evidence

The numerical agent chooses calculations from the physical Hamiltonian,
constraints, prior observations and available resources. It checks the
quality of the states and interprets the finite measurements. A separate
comparison role receives the target predictions. Each question determines
which measurements are useful and whether a larger calculation is warranted.

<details>
<summary><strong>Contents</strong></summary>

- [Inputs and ownership](#inputs-and-ownership)
  - [Research scale, method choice and stopping](#research-scale-method-choice-and-stopping)
- [Mandatory numerical arithmetic](#mandatory-numerical-arithmetic)
- [Standard eigensolver boundary](#standard-eigensolver-boundary)
  - [Spectral failure terminology](#spectral-failure-terminology)
- [Observable inputs and spectral scope](#observable-inputs-and-spectral-scope)
  - [Topological comparison boundary](#topological-comparison-boundary)
  - [Scientific screening order](#scientific-screening-order)
  - [Finite-size analysis of topological data](#finite-size-analysis-of-topological-data)
  - [Cost of topological measurements](#cost-of-topological-measurements)
  - [Consequence for the low-energy consumer](#consequence-for-the-low-energy-consumer)
  - [Resource-informed size preflight](#resource-informed-size-preflight)
  - [Explicit conserved-sector representations](#explicit-conserved-sector-representations)
  - [Small full spectra as pilot studies](#small-full-spectra-as-pilot-studies)
  - [Adaptive solver and candidate evidence](#adaptive-solver-and-candidate-evidence)
  - [Independent finite interval counts](#independent-finite-interval-counts)
- [Explicit size selection and missing evidence](#explicit-size-selection-and-missing-evidence)
  - [Coverage-limited finite-size gap assessment](#coverage-limited-finite-size-gap-assessment)
  - [Conditional extrapolation across comparable sizes](#conditional-extrapolation-across-comparable-sizes)
  - [Generated qualification and numerical-agent improvement](#generated-qualification-and-numerical-agent-improvement)
  - [Numerical test selection and autonomous acceptance](#numerical-test-selection-and-autonomous-acceptance)
  - [Local algebra and representation choice](#local-algebra-and-representation-choice)
- [Scientific size requirements and the current consumer gap](#scientific-size-requirements-and-the-current-consumer-gap)
  - [Memory and low-energy state coverage](#memory-and-low-energy-state-coverage)
- [Spectrum and candidate allocation](#spectrum-and-candidate-allocation)
- [Local, ordered-product and entanglement measurements](#local-ordered-product-and-entanglement-measurements)
- [Conditional quantities](#conditional-quantities)
  - [Joint ordinary translation and physical states](#joint-ordinary-translation-and-physical-states)
  - [Physical prerequisites](#physical-prerequisites)
- [Execution, review and evidence](#execution-review-and-evidence)

</details>

| Decision | Relevant evidence |
| --- | --- |
| Which problem is being solved? | [Physical inputs](#inputs-and-ownership), [arithmetic](#mandatory-numerical-arithmetic) and [solver checks](#standard-eigensolver-boundary) |
| Which states were actually resolved? | [Sector coverage](#observable-inputs-and-spectral-scope), [spectral gaps and candidate subspaces](#spectrum-and-candidate-allocation) |
| Is another geometry or size needed? | [Size selection and missing evidence](#explicit-size-selection-and-missing-evidence) |
| What can distinguish competing explanations? | [Local and entanglement measurements](#local-ordered-product-and-entanglement-measurements) and [conditional quantities](#conditional-quantities) |
| What should accompany a result? | [Execution, review and evidence](#execution-review-and-evidence) |

Use [numerical operations](../../prototype/autotqft/numerical/README.md)
on ordinary physical and state files, directly or through the
[research host](../guides/numerical-research.md#ordinary-file-numerical-research).
The [former first-round recipe](../reports/numerical-batch-retirement-2026-09-11.md)
is retired. Study-specific requests and collection formats in this guide
apply only to [original evidence and already submitted work](../ARCHITECTURE.md#full-chain-and-numerical-owners).

## Inputs and ownership

The numerical task contains the normalized physical model, explicit physical
research conditions and the selected question/resources. Research selects
shapes, boundaries, parameters and applicable solver options through ordinary
numerical operations. Definitions, local operators and imposed physical
conditions remain the supplied problem. Target predictions and benchmark solutions
belong to independent evaluation/comparison, not numerical research inputs,
history or continuation feedback. The agent may form hypotheses from its own
Hamiltonian analysis, general physics and observations. Those hypotheses do
not establish spectral coverage, ground-space identity or a phase. Preserve
historical exposure truthfully; informed records cannot be relabelled blind.
The input/history boundary is specified in
[Numerical input](numerical-input.md#separate-numerical-session).

Preparation, continuation and direct worker intake enforce this boundary:
optional research packets explicitly declare `target_answers: not_supplied`
and carry general references only. There is no target-disclosure override.
Historical readers preserve the original exposure declaration and observations
for separate target-aware comparison; relabelling does not make informed
history eligible for new numerical research. The supplier remains responsible
for free-text/reference contents; no declaration proves ignorance.

The solver, error, coverage and observable requirements below apply to each
selected operation. A low-energy partial spectrum or selected DMRG state is
not complete by assertion. The finite MPS method has small-system ED
qualification and shares public planning, execution, retained-state refinement
and supported measurements. Actual job lifecycle and autonomous research need
their own evidence in addition to method correctness. Current qualification
belongs in status and its linked receiving reports.

For the project's 2+1D studies of intrinsic topological order, the numerical
research role selects its initial and subsequent methods from the physical
question, compatible prior evidence, applicable representations and actual
solve-plus-measurement cost. There is no mandatory ED-first order or ED-to-DMRG
ladder. Small ED can supply valuable spectral and size/geometry evidence as well
as an implementation reference. The role coordinates the method modules and
reads their diagnostics, uncertainties and retained-state references. An ED
candidate state count is evidence to investigate, not a required DMRG answer.
Independent target comparison retains the boundary above.

### Research scale, method choice and stopping

Choose an informative initial problem or reuse compatible qualified evidence.
Its geometry and filling must address the supplied physical Hamiltonian and
question; a published production size or expected multiplicity is not an
initial allocation. When practical and relevant, complete small spectra provide
a strong reference for that finite problem. Qualified partial ED retains its
distinct convergence, state-precision and coverage evidence; it is not
automatically ground truth merely because the method is called ED.

For method planning, use the maximum authorized local allocation, bounded by
actual machine/process capacity. Temporary occupation by other jobs affects
admission and waiting, not the intrinsic feasibility of ED or a reason by itself
to change the numerical method. The resource boundary is specified in
[Numerical input](numerical-input.md#cost-estimates-and-numerical-review).

Before an expansion, identify the unresolved physical question, the observation
expected to distinguish alternatives, and the complete solve-plus-measurement
cost. Compare useful ED, finite-DMRG and retained-state measurement alternatives
at the physical scale, geometry and achievable accuracy needed by that question.
ED exhaustion is not a prerequisite to selecting DMRG. It is legitimate to
retain an unresolved conclusion when no applicable method can answer the
question within the allocation; method switching does not promise a result.

Choose the next size from the evidence already obtained. A tentative larger
geometry and its requirement estimate are planning information, not a promise
to run it or evidence that a guessed DMRG bond dimension will suffice there.
Use achieved state/observable convergence on smaller problems to revise the
next request. Fixed-bond comparisons across sizes do not establish comparable
accuracy. This is an adaptive research sequence, not a fixed list of sizes or
a requirement to finish every possible refinement before exploring geometry.

The same research role carries forward the physical definition, applicable
references, observed alternatives and numerical limits. DMRG retains distinct
finite-bond and finite-size checks. A single converged MPS cannot replace ED's
full-spectrum ground-space count or gap evidence. A change from torus to
cylinder is an explicit new geometry, not a silent substitute for the same
finite problem.

Elapsed-time estimates guide submission and periodic scientific review. A
study episode should return a useful bounded assessment, including a defensible
nonresult, rather than expand sizes indefinitely. Continue only for an explicit
unresolved question with plausible information gain and acceptable remaining
cost. A time estimate expiring does not kill a running solve. An explicitly
authorized total cost limit constrains new work and any separately authorized
intervention; the agent must not silently renew that limit. Reuse original
states and results at supported boundaries.

DMRG uses explicit `max_sweeps` and `trunc_params.chi_max`; there is no
mandatory sweep ladder or automatic adoption of a library default. The
researcher selects these settings from evidence. A sweep limit is not evidence of
convergence or a walltime termination rule. A completed compatible MPS can
initialize a refinement, but its native environments are rebuilt. Compare
longer native runs and warm-started segments by observable accuracy, convergence
diagnostics and complete restart cost before changing this policy. Periodic
review should inspect meaningful startup/sweep diagnostics and trends; C
reports execution and the numerical role makes scientific judgments. Reading
every log page is not itself a convergence test.

The objective is reliable bounded judgment for reasonable effort, not a
mandatory positive or negative phase assignment. The observable hierarchy
also allocates effort: inexpensive numerical/physical checks provide early
feedback, while expensive size growth and entanglement/modular measurements
need a question they can usefully resolve. An inconclusive affordable study
may be parked with its evidence and limits. Insufficient resources,
nonconvergence and unresolved finite-size effects do not refute the phase.
Do not keep expanding until a literature answer or preferred conclusion appears.
This is a verifier in a search across many Hamiltonians, not an obligation to
finish a publication-level investigation of every candidate. Before further
refinement, assess whether the attainable new evidence could change the scoped
physical conclusion, distinguish a consequential alternative or improve the
proposer's next decision. Additional accurate digits with no such consequence
are not a sufficient reason to continue. A promising supported candidate,
evidence against a tested interpretation, and an explicit unresolved question
can each provide useful feedback at their actual evidential scope. This does
not lower numerical correctness requirements or turn an estimate into a limit.

For a search over many Hamiltonians, assess the feedback loop as a whole:
queue delay, computation, measurement, agent/tool latency and cumulative cost,
together with scientific correctness and calibrated uncertainty. Reuse
qualified implementation evidence rather than rerunning developer suites for
each candidate; per-result quality checks remain. Judge the research benchmark
by useful reliable feedback per allocated effort, including justified stopping,
not by the largest size or number of computed observables. Relative candidate
priority may allocate more effort to a promising unresolved question; the
numerical role selects experiments within the authorized allocation.

Qualify this behavior with the selected benchmark models through the ordinary
research path, withholding evaluator reference sizes and target answers. Cover
affordable ED continuation, temporary resource contention without a false
method switch, a needed scale beyond the authorized ED capacity, DMRG
applicability limits, inconclusive finite-size cases that must remain unresolved,
and low-value growth that should stop. Compare achieved states/measurements
with appropriate qualified references and assess the actual decisions.
Literal literature reproduction remains a separately labeled developer task.
These are integration/behavior qualification requirements, not a new controller,
fixed size ladder, method-selection formula or additional role prompt.

**DMRG qualification against small-system ED.** Every new or changed DMRG
model implementation, lattice/chain mapping, solver path or measurement
implementation must be benchmarked on representative small systems against
qualified ED before its affected capability is treated as validated. Choose
representative sizes that permit full diagonalization for the reference,
matching the physical Hamiltonian, geometry, boundary conditions, local basis,
mode order and declared sector. Merely using
a standard DMRG library or passing its native stopping condition does not
satisfy this requirement. Reuse applicable qualification for an unchanged path;
this does not require fresh ED before every supported larger calculation.
Per-result accuracy, coverage and observable checks remain necessary for the
claims made.

1. **Hamiltonian construction.** Compare the represented MPO with an
   independently assembled ED Hamiltonian in the matched basis, including
   operator normalization, support multiplicities, complex phases, boundary
   terms and fermionic signs. Check the matrix/operator action and Hermiticity;
   agreement of energies alone is insufficient. Diagonalizing the same
   unverified MPO is not an independent construction check.
2. **States and convergence.** Vary bond dimension, sweeps and relevant
   truncation/local-solver tolerances while retaining double precision. Compare
   achieved energies, eigenstate residuals and states with ED. Use fidelity for
   a resolved nondegenerate state; for a degenerate subspace, check leakage and
   the claimed span/coverage without requiring identical basis vectors. Test
   whether the convergence policy detects inadequate accuracy, including a
   stable but incorrect result. A finite energy, Gram independence or small
   successive-sweep energy change does not certify an eigenstate or coverage.
3. **Measurements and their convergence.** First compare MPS contractions and
   independent ED-basis evaluation on the same physical state, so measurement
   implementation errors are distinguishable from state-approximation errors.
   Then check that observables converge to the appropriate ED reference as the
   DMRG state is refined. Cover each implemented measurement path, including
   local and string correlators, EE/ES and, where applicable, MES/S/T under
   matched partitions, state choices and gauge conventions. Arbitrarily rotated
   degenerate basis vectors need not have identical state-specific observables.

Retain matched inputs, reference quality, achieved errors and the validated
scope. A fixed-particle-number or other sector ED reference must be matched by
an explicitly enforced DMRG sector; a product initialization does not establish
that optimization remains in it. The finite MPS adapter accepts ED's explicit
additive integer charges and product parity gradings. It proves conservation,
keeps the physical basis order and uses native charge blocks throughout the
optimization. Translation-sector MPS requests are not implemented. Native
`ED_all`, which may change charge, is refused for a fixed-sector request.
Reuse that qualification within unchanged supported paths; a newly
computed larger size does not require a duplicate reference campaign. Its
actual state and measurement convergence still require assessment. Small-size
agreement does not establish large-size accuracy, and a larger-size plateau
does not replace the small-system ED benchmark. These checks qualify numerical
implementations; they do not impose a fixed observable bundle on every study.

For repeated starts or refinements, `mps.compare_results` reports all pairwise
energy, normalized overlap and explicitly selected observable differences.
The declared tolerances are scientific comparison choices, not float formats.
A lower trial energy challenges a higher estimate only for the same variational
target. Candidates with different orthogonality constraints can legitimately
have different energies; the comparison reports those differences without
judging either candidate's eigenvalue index or precision. Agreement among
trials supplies empirical evidence only. Native sweep stability remains a
separate diagnostic. Equal energies with distinct states or measurements may
reflect degeneracy; no blanket convergence, complete GSD or gap is inferred.
Finite-bond comparisons require the identical Hamiltonian, geometry and sector;
different sizes belong to a separate physical analysis.

Finite DMRG can also request `create_experiment.orthogonal_experiment_ids`: explicit completed MPS
references from the current study or supplied history, with the identical
Hamiltonian, geometry and native sector. TeNPy's ordinary two-site engine
projects against these states; it does not repeatedly subtract a measured
eigenvalue or introduce a project-owned eigensolver. The references, source
records and binary tensors are bound alongside any distinct `initial_experiment_id` in
the original C job. Costs include the simultaneous reference copies, overlap
environments and local projection work, including references with larger bonds
than the new trial. Originals remain unchanged.

The native projected operator `P H P` has zero modes in the excluded directions.
Before projection the adapter adds a recorded negative identity shift, using
the compiled local-product norm upper estimate with a safety margin, so those
zeros cannot be the lowest allowed energies merely because of an arbitrary
physical energy origin. Both native dense and Lanczos local solves follow
this convention. Returned physical energies and live sweep energies undo the
shift; raw native sweep statistics retain the declared shifted convention.
Final normalized overlaps with every reference are reported. Approximate
references can exclude genuine low-energy components, and finite bonds can
prevent accurate optimization or orthogonality. Neither a small overlap nor
the number of references certifies the next eigenvalue index, ground-state
degeneracy, an excitation gap or complete manifold coverage. Candidate quality
and the applicability of subsequent MES or modular measurements remain
scientific analysis obligations.
The local norm bound uses the smaller of the Frobenius bound and the standard
`sqrt(norm_1 * norm_infinity)` bound. In particular, long Pauli/JW parity strings
retain norm one instead of inducing an exponentially inflated energy shift.

Small-system cross-method comparisons can request `measure(kind="ed_overlap")`
on a retained MPS and an original ED frame of the identical physical model and
geometry. Explicit prefix counts select mathematical spans, not prescribed GSD.
The comparison reports normalized overlaps, span distances and reference
rank/Gram diagnostics while preserving the ED source's quality, sector and
coverage evidence. Standard SVD determines the projector without replacing the
original eigenvectors. Native right-canonical MPS tensors are contracted only
on prefixes of the original ED physical coordinates. Omitted branches contribute
their norms directly to the span distance; they are not discarded or obtained
by subtracting nearly equal probabilities. Thus a small ED charge sector does
not require a complete physical ket. The declared `max_dimension` applies to
the number of retained ED coordinates used by the comparison. Check this count
from the bound summary before loading either state archive, including the
physical-coordinate count of a reconstructed symmetry block. Estimates include
native canonicalization, prefix batches and the original ED/SVD workspaces;
they arrange execution and do not refuse a scientific request. The comparison
remains optional and does not establish the ground-space meaning of a span.

MPS rearrangement and compressed ED measurement estimates may tighten
conservative rank bounds using exact charge counts when the same cheap
charge-domain bound shows that counting is small.
Large or sparse charge domains retain the conservative unrestricted bound;
optional precision in an estimate must not enumerate an exponential domain
before a cheap measurement. This changes neither the selected sector nor the
native contraction, truncation settings, observable or scientific accounting.
Exact sector enumeration remains a separate explicitly selected operation.

## Mandatory numerical arithmetic

All approximate physical numerical data and computations use IEEE double
precision. Real values use `float64`; complex values use `complex128`, whose
real and imaginary components each use binary64. This includes coefficients
after their symbolic conversion, Hamiltonian actions, initial/search/state
vectors, preconditioners, eigensolves, residuals, orthogonality and subspace
checks, gaps, observables, numerical scaling calculations and saved arrays.
Single, half, reduced-mantissa accelerator and mixed-precision kernels are
prohibited. Solver tolerances specify convergence and scientific error
requirements; they never select a narrower floating format. Exact symbolic
definitions, integer/rational proof arithmetic, counts, indices and masks
retain their exact types.

The numerical array boundaries in
[`numerical_precision.py`](../../prototype/autotqft/realization/numerical_precision.py)
refuse other floating formats before a conversion can hide them. Native solver
and preconditioner outputs are checked before further computation or storage.
An already rounded single-precision result cannot be repaired by upcasting.
A future backend must qualify its actual kernel arithmetic as well as its
input/output types; a double output buffer alone is insufficient evidence.

The ED dtype follows the represented Hamiltonian. Complete exact real symmetric
actions use `float64` matrices, starts and eigensolves. Complex Hermitian
actions use `complex128`. In particular, products of locally complex operators
can define a real Hamiltonian; local operator spelling does not select the
solver dtype. Non-Hermitian inputs are refused by these Hermitian consumers.
A complex observable or a separately specified complex diagnostic can act on
real eigenvectors without changing the original eigensolver arithmetic.

New real matrix-free results remain real in the archive. The same array reader
also accepts historical `complex128` states; completed archives remain
unchanged. Storage planning may conservatively budget complex double arrays,
but that proxy must not force real computation into complex arithmetic.

## Standard eigensolver boundary

ED uses established numerical libraries with substantial independent scientific
use and a sustained maintenance record. Obscure or weakly maintained packages
are not production dependencies. Evaluate the actual native implementation
and its maintained binding; a familiar wrapper name or a few successful local
benchmarks alone does not qualify either. A mature stable library need not have
frequent new releases to satisfy this requirement.

Production ED is independent of QuSpin, including Hamiltonian and basis
construction, symmetry reduction, eigensolver calls and measurements. QuSpin
is used only for explicitly invoked independent qualification through the
optional `requirements-quspin.txt` dependency set. Production code must not
depend on QuSpin directly, transitively or through the qualification modules.

Do not develop or extend an in-repository eigensolver algorithm. Project code
may assemble the Hamiltonian, provide `matvec`/`matmat`, choose documented solver
parameters and initial blocks, improve array layout or workspace handling, and
validate returned energies and subspaces. These calling-layer improvements are
not custom eigensolvers. Focused upstream or local fixes that preserve the
standard algorithm are also allowed when the defect, patch and regression
evidence are explicit; prefer upstream fixes and avoid a long-lived algorithm
fork. Writing new search, restart, locking or iterative recovery machinery is
algorithm development even if its projected solves call LAPACK.

The release target is one public sparse-ED interface with default and robust
paths, sharing double precision, original accuracy, lowest-k and complete-cluster
subspace requirements. They may use two configurations of one standard
implementation or a qualified complementary standard implementation. Robust
means demonstrated recovery of difficult requests at the same criteria, not
merely a slower execution or relaxed acceptance. A finite reference test compares
ordered energies and complete degenerate-cluster projectors; a request cutting
through a degenerate cluster does not determine a unique k-dimensional span.
Small residuals or agreement between two runs alone do not certify lowest-k
completeness. Use the default path ordinarily and automatically try robust
when numerical nonconvergence or a failed accuracy check warrants recovery;
robust can also be selected directly for a justified difficult request. Both
calls solve the same problem at the original precision. Inadequate physical
gap or scaling evidence alone is not eigensolver nonconvergence. Further
unresolved work returns to numerical research rather than an expanding automatic
solver cascade. Dense diagonalization remains the
small-system method and reference, not a large-sparse fallback.

The implemented default uses SLEPc block LOBPCG with one standard generalized-
Davidson recovery; robust uses generalized Davidson directly. The
[calling policy below](#adaptive-solver-and-candidate-evidence) specifies the
native settings and unchanged acceptance criteria. Custom residual recovery
is retired from live execution; its original source and completed evidence
remain historical. The [qualification report](../reports/numerical-standard-hermitian-ed-2026-09-13.md)
records the small complete-reference controls and larger physical requests.

### Spectral failure terminology

Use one fixed finite Hamiltonian and the same declared sector. Let
`E1 <= ... <= ED` count eigenvalues with multiplicity, `k` be the requested
number of eigenpairs, `m` the returned number and `q` a subsequently selected
low-energy subspace dimension. These are different quantities. A successful
lowest-k request requires `m=k`, the correct ordered energies at the declared
tolerance, independent orthonormal directions and the correct eigenspaces.
Compare complete degenerate clusters by their spans. If k cuts an exactly
degenerate cluster, the boundary directions must lie in that cluster with the
requested rank; that boundary does not define a unique k-dimensional low-energy
span. Complete clusters below it must still be fully represented.

Use the following terms in development, agent analyses and future reports:

| Term | Meaning |
| --- | --- |
| Window truncation | The requested k is too small to contain the full manifold being studied, or its exterior level. The solver may still have returned the correct lowest k. |
| Manifold-selection error | The analysis selects q states and claims they exhaust a specified manifold although that manifold is larger. This can occur even when the solver correctly returned enough states. Merely retaining a smaller candidate q is not such a claim. |
| Lowest-k spectrum error | An independently justified comparison shows that the ordered returned energies differ from E1 through Ek beyond the declared tolerance. Missing a lower state and returning a higher state in its place is this solver-correctness failure. |
| Partial return / nonconvergence | The solver returns m<k, or fails its convergence requirements. State requested and returned counts; do not report the whole request as successful. |
| State/subspace precision failure | Returned directions or a complete-cluster span fail their declared accuracy or rank/orthogonality requirements. Accurate energies alone do not exclude this failure. |
| Unverified lowest-k correctness | Available evidence does not establish that the returned frame is the correct lowest-k result. This is not an observed wrong spectrum or proof that a state was missed. |

For an exact spectrum beginning `[0,0,0,0,1,...]`, requesting k=2 and returning
two independent ground states is a correct solve with a truncated ground
manifold. Requesting k=4 and returning `[0,0,0,1]` is a lowest-k spectrum error.
Both can be described colloquially as finding too few degenerate ground states;
therefore that phrase alone does not identify the defect. Report the requested
count and the actual ordered spectrum. Duplicate directions do not supply
additional degeneracy even when their energies agree.

Do not use "missing states", "incomplete degeneracy" or "coverage problem"
alone as a failure diagnosis. Specify the category above, affected request or
selected q, energy/state tolerances and independent evidence. Multiple failures
may coexist. An unresolved reference precision or a residual-only check cannot
by itself establish a lowest-k spectrum error. Failure classification does not
identify whether its cause is the project action, adapter or native library;
attribution requires separate reproduction and implementation checks.
Keep all existing archive fields
and historical outcomes unchanged; these terms clarify their interpretation.

## Observable inputs and spectral scope

The initial ground-state measurement routes do not inherently require the full
eigensystem of the physical Hamiltonian. Their shared numerical input is a
qualified low-energy window and usable wave functions in the physical basis.
The complete-spectrum requirement of the currently registered dense consumer
is an implementation/qualification boundary, not an observable requirement.

ED and DMRG share physical definitions and evidence requirements. Their
estimators and numerical convergence diagnostics differ. The current numerical
scope is accurate extraction of the following data for gapped 2+1D intrinsic
topological order, together with the diagnostics needed to interpret them.
These remain the agent's general extraction targets, selected progressively
by scientific need and applicability. The
[numerical release criteria](../ROADMAP.md#numerical-topological-extraction-release)
define a separate milestone and do not narrow those research targets.

### Topological comparison boundary

This table defines the complete general extraction goals and their meanings,
not a mandatory bundle for every Hamiltonian. The separate
[first-release acceptance](../ROADMAP.md#first-release-benchmark-and-publication-boundary)
specifies the benchmark evidence required for that milestone; it is neither
a reduction of this list nor an agent stopping rule. Gap and splitting are
physical premises/diagnostics; MES and physical actions are extraction methods.

| Data compared with category/TQFT | Numerical meaning and required conventions |
| --- | --- |
| Topological GSD / state-space dimension | A qualified ground manifold on a specified spatial topology with declared boundary, sector and, where relevant, spin-structure conditions. For a bosonic UMTC on an unpunctured torus, compare with the number of anyon types. A finite near-degenerate prefix is initially a spectral observation, not established topological GSD. |
| TEE gamma / total quantum dimension D | A justified region or width estimator with state, sector, boundary and finite-size corrections assessed. The vacuum disk convention predicts gamma=log(D), D^2=sum_a d_a^2. An ordinary entropy or one microscopic subtraction is insufficient. |
| Individual quantum dimensions d_a | Qualified sector-dependent entanglement information or d_a=S_0a/S_00 from a measured S with identified vacuum and conventions. The latter is derived evidence, not another independent measurement. |
| Modular S | The complete complex matrix from qualified MES cuts or an identified physical modular action, retaining basis, vacuum, label and oriented-cycle conventions. Matrix magnitudes alone are insufficient. |
| Topological spins theta_a / relative T | A qualified twist or modular-action extraction. Compare topological T=diag(theta_a); distinguish any unresolved overall framing phase or modular-word ambiguity from measured spins. |

These formulas require the declared physical interpretation; they do not
automatically extend a bosonic UMTC prediction to a fermionic/spin TQFT,
boundary or defect problem. Fusion coefficients derived by Verlinde and
bosonic c_minus modulo 8 derived from dimensions and twists are consistency
checks on those measured inputs, not independent extraction successes or an
absolute-central-charge measurement. S/T agreement alone need not identify a
category uniquely.

Measured-S dimensions are available without a target: three-cut results retain
`dimension_candidates` for every possible vacuum column, and each generator
candidate retains its `dimensions`. The existing comparison owner uses the
same `dimensions_from_s` arithmetic. Neither owner chooses a vacuum by target
agreement or replaces complex finite ratios with positive real values. A
two-cut overlap with unresolved S supplies no such dimension estimate.

The ratio output records the denominator magnitude and leaves its error
`not_estimated` unless a separately justified absolute S-entry error assumption
is supplied to the numerical function. An extraction or comparison tolerance
does not supply that assumption. For denominator magnitude `b` and uniform
entry error `e < b`, the conditional absolute errors are at most
`e*(1+abs(d_a))/(b-e)` and `e/(b*(b-e))`; the vacuum ratio is identically one.
If `e >= b`, the ratio has no finite bound under that assumption. These are
perturbation estimates in a fixed convention, not floating-point certificates,
state-accuracy findings or finite-size corrections. Automatic measurement
outputs currently leave this error unknown; the function does not invent it.

Numerical qualification asks whether the given Hamiltonian's states and the
applicable finite observables are accurately computed at the stated precision.
Agreement with an expected phase is a separate question, not the benchmark's
success criterion. A reliable discrepancy, or a precise raw overlap whose
interpretation as S is unresolved, remains useful evidence. Hu/Xiao controls
qualify this computation and inform general methods; their expected answers,
sizes and parameter schedules must not become the research agent's recipe.
Scientific correctness and accuracy precede efficiency and parameter selection.

An evaluator nevertheless needs the benchmark's expected physical regime,
candidate TQFT, finite reference data and competing explanations to judge the
agent's scientific reasoning. A scalar accuracy threshold alone cannot assess
whether the evidence distinguishes those explanations. Keep this reference
knowledge in developer/evaluator material, outside ordinary blind role inputs
and model-independent tool/harness logic. Known topology does not force every
small instance to display it, and failing to recover it is neither automatically
a tool defect nor sufficient evidence against the bulk phase.

Choose accuracy goals from the physical distinction being assessed and the
sensitivity of its extraction. Reliable final topological data may need only
modest resolution, while achieving it may require substantial state or subspace
refinement. Correct Hamiltonian/operator action, relevant low-state and sector
accounting, valid measurement conventions and truthful uncertainty remain
essential. Their validity is distinct from requesting many digits in every
final observable. All numerical arithmetic remains double precision.

Keep the meaning of a numerical check distinct from an empirical physical
comparison threshold. A looser desired S/T resolution does not authorize a
different rank, silently discarded directions or hidden leakage. Report the
measured defects, conditioning and the criteria actually applied. ED and MPS
should expose equivalent diagnostics where they implement the same operation;
no single status or shared tolerance replaces the physical assessment below.

TQFT supplies universal low-energy, long-distance data; finite lattice
observations can have physical corrections. For example, the
[TEE construction](https://arxiv.org/abs/hep-th/0510092) distinguishes the
universal constant from terms vanishing with region size, while the
[flat-band modular study](https://arxiv.org/abs/1305.2255) investigates universal
modular information across a phase. Effective-theory applicability is not a
license to absorb an incorrect state or measurement into a fitting tolerance.
Separate numerical error, physical finite-size/geometry dependence and
extraction assumptions. Refining a state at one geometry cannot eliminate
physical finite-size effects.

Judge useful precision through the actual observable and the physical
distinction at issue. Native stopping criteria and energy stability alone do
not guarantee accuracy; conversely, failing an unnecessarily tight native or
developer benchmark threshold need not defeat a weaker physical claim whose
accuracy is independently supported. A benchmark's tight comparison criterion
is not automatically a production tolerance or a phase-identification gate.
When adequate controls support the same scoped interpretation under justified
uncertainty, further precision is optional unless an explicit task requires it.
If ambiguity instead comes from geometry or missing physical premises, assess
a discriminating comparison or an unresolved endpoint rather than polish the
same scalar indefinitely. No universal tolerance, significance percentage,
fixed state/observable accuracy ratio or requirement for every native flag is
prescribed.

An initial goal chosen by the agent may be revised for a stated physical reason,
preserving the original criteria, measurements and failed comparisons. Explicit
task requirements remain binding; target agreement or computational inconvenience
alone does not justify relaxing them. Assess support for intrinsic order and
discrimination among relevant interpretations at the resolution actually
achieved; do not demand a unique classification when the data cannot supply it.
In particular, evidence supporting intrinsic topological order with its
specific TQFT unresolved is a valid completed numerical assessment. Record the
observations, uncertainties, physical premises and remaining identification
question through the existing analysis fields; no category name or catalogue
match is required. Missing identification alone must not block numerical
delivery, require additional sizes or make exact F/R construction a numerical
task. Useful applicable measurements remain subject to the same extraction and
stopping criteria. A classification question goes to comparison/theory;
unresolved state accuracy, geometry or measurement interpretation remains a
numerical question. Completion of the numerical study does not complete either
category identification or mathematical verification.

Size planning is sequential scientific reasoning, not a preset ladder or a
requirement to finish every preflighted instance. Select the initial calculation
or compatible retained evidence for the physical question. Compare the spectral domain,
filling, commensurability, boundary class, aspect ratio and shortest periodic
length before interpreting a sequence; fixed-width growth alone does not
establish a two-dimensional limit. Raw trends can be useful when there are too
few controlled points for a justified fit. A DMRG path needs applicable matched
ED/DMRG qualification; a change affecting that qualification needs new controls.
Actual state and observable convergence informs the next research request.

An unresolved endpoint needs an assessment of useful next work and its complete
cost. The next calculation need only materially reduce an important
uncertainty, not settle the thermodynamic phase alone. Neither a list of future
questions nor a generic finite-size limitation supplies that assessment.
Conversely, supported conventional screening or an answered finite question
can justify stopping. These are research judgments in the existing role;
there is no fixed size ladder, mandatory fit, per-size benchmark, automatic
phase verdict or additional execution gate.

The existing handoff keeps three questions separate: numerical reliability,
compatibility with a specified category/TQFT under stated conventions, and
evidence that a Hamiltonian realizes a phase. Retain the measured values,
state/manifold selection, uncertainty, geometry and operation assumptions in
the original numerical resources. The comparison consumes these records and
a separately justified mathematical prediction; proposer feedback receives
both. A `computed` or `compared` status is not a topological-order verdict.

Testing a specified candidate does not require a complete category
classification. A retained verified category and its additional physical
structure can supply conditional predictions. Matching partial data does not
prove uniqueness: inequivalent modular categories can share the same S/T
([Mignard and Schauenburg](https://arxiv.org/abs/1708.02796)). Without an
applicable target, numerical consistency diagnostics are not a proof that a
unitary modular category exists. A concrete missing mathematical witness or
structure is a question for the category side; finite-state precision,
geometry and microscopic correspondence remain numerical/lattice questions.
No match in a partial catalogue is a coverage limitation, not nonexistence.

The default destination remains the existing comparison and lattice feedback
chain. A specific question raised by a target-free finding can also use the
existing category `method-development` task: supply the original finite data,
uncertainty, conventions and unresolved branches, and ask for a compatible
complete exact witness or a precise mathematical question. This is an informed
follow-up, not a blind prediction. Ordinary complete verification owns its
category validity; the separate physical interpreter and comparison retain
the original numerical evidence. Neither unique classification nor Hamiltonian
realization follows. The [actual interface experiment](../reports/numerical-p1-autonomous-qualification-2026-09-26.md#strict-follow-through)
requires no complete category catalogue or new mandatory reverse pipeline.
The [output-boundary probe](../reports/numerical-topological-output-boundary-2026-09-24.md)
tests the existing route without changing that boundary.

The existing target-aware `compare_quantity(quantity="modular_data")` consumes
an already extracted `modular_s.S` or the branches of a retained `S` or `U*S^-1`
interpretation. It compares complete complex S and available relative-twist matrices and
derives conditional `d_a=S_va/S_vv`, `D=1/S_vv` from that same S. One explicit
`correspondence.target_indices` permutation applies jointly to all quantities;
`s_direction` and `twist_direction` relate the measured generators to the
prediction as `forward` or `inverse`, with a supplied reason. These are
interpretation hypotheses, not automatic anyon identifications. Omitted
correspondences/directions stay unresolved. Every original vacuum branch remains,
including branches inconsistent with that particular label hypothesis.

This consumer does not search permutations, conjugate a measured result to
improve its agreement, rescale or orthogonalize S, infer an operation from an
arbitrary projection, or replace unresolved two-cut overlaps with S. Inverse
conventions act on the conditional theory prediction; measured finite matrices
and their defects remain unchanged. Optional comparison tolerance measures
absolute complex discrepancies (chord distance for normalized twists), not
absolute numerical uncertainty or a phase-acceptance criterion. Original
state/observable precision, coverage, leakage, nonorthogonality and finite-size
limitations retain their own evidence. Missing numerical error estimates remain
missing even when a finite comparison is close.

The assessment's equal-prediction check uses the quantities actually compared
in the measured column order and declared generator directions. It includes
complete complex S, measured relative twists and their derived dimensions;
unmeasured twists and abstract label names supply no extra discrimination.
Distinct modular predictions must not be mistaken for equal absent GSD/TEE
fields. Passing this factual check permits a scoped interpretation to be
recorded; it does not establish its scientific adequacy or identify a phase.

Keep physical qualification distinct from this comparison data. Low energies,
candidate counts, internal splitting, exterior separation and their size,
geometry and sector dependence assess the candidate ground manifold and bulk
gap. Category data do not predict their nonuniversal energy values. Projected
local operators and, when needed, order parameters, correlations, structure
factors and correlation lengths test competing interpretations or estimator
length scales. Residuals, orthogonality, coverage, variance, bond/sweep
convergence and action leakage assess numerical or operation quality.
None of these diagnostics substitutes for an unmeasured topological quantity.

MES is a basis-construction/extraction method, not an additional topological
invariant. Ordinary EE/ES and generic string/loop expectations likewise do not
become category comparison data without a justified extraction relation.
ES, including particle and symmetry-resolved spectra, and level counting are
optional auxiliary evidence, not generic target topological data or acceptance
requirements. This boundary is independent of the release version. Missing ES
or unfinished ES interpretation, autonomous selection or qualification does not
itself fail a benchmark or block release. Existing tools and observations may
support a concrete scientific question; their availability, a reference paper's
use of ES or an unresolved MES/S result creates no compulsory ES follow-up.
Generic microscopic F/R extraction, new general response/Berry/Chern studies,
loop discovery and a general physical/adiabatic-transport capability are outside
this release scope. A path or contraction improvement is justified here only
as a means to accurate extraction of a listed quantity, with a concrete
missing consumer. Existing optional tools and historical evidence retain their
declared domains; they create no additional measurement obligation.

### Scientific screening order

For these studies, prioritize evidence in this order:

1. **Qualify the numerical evidence.** Check convergence, ordered spectral
   coverage, relevant conserved sectors and the precision needed by each state
   observable. An unresolved numerical result cannot establish a physical gap
   or absence of degeneracy.
2. **Investigate an isolated candidate ground manifold.** On compatible periodic
   tori, track competing q, internal splitting `E_(q-1)-E_0` and exterior
   separation `E_q-E_(q-1)` across useful sizes and geometries. For a nontrivial
   anyon phase, seek evidence for the appropriate torus multiplicity, vanishing
   splitting and a nonzero bulk gap. A finite level spacing alone is not that
   gap; exact finite-size degeneracy is not required. Neither one gap ratio nor
   the supplied target chooses q. Distinguish growth of both physical cycles
   from fixed-width growth. Different aspect ratios of the same topology need
   not have different topological GSD. Open boundaries and cylinders require
   their own boundary/sector analysis, not the torus multiplicity test.
3. **Test the physical origin of that manifold.** Examine full projected local
   operator matrices, connected correlations, relevant structure factors and
   symmetry labels. Check local distinguishability and competing conventional
   order before assigning the multiplicity to topology. Equal diagonal
   expectations alone do not test `P O P = c P`; the q=1 condition is vacuous.
   If conventional order is present, resolve its sectors before assessing any
   remaining topological multiplicity; coexistence is not excluded by a
   local-order signal alone.
4. **Select measurements that distinguish topological hypotheses.** Use TEE on
   justified region families, MES when its cut-dependent bases are useful, and
   modular measurements through qualified cuts, actions or paths. These are
   distinct estimators, not a mandatory TEE-to-MES-to-S/T sequence. Assess
   correlation-length separation and finite-size corrections where needed.
   Compare frozen numerical evidence with conditional TQFT predictions through
   the separate target-aware consumer; ordinary numerical inputs remain without
   supplied target answers.

This order sets scientific priorities and evidential dependencies, not a new
execution stage or a per-job measurement bundle. Distinguish the accuracy of a
finite measurement, its conditional topological interpretation and a
thermodynamic claim. Establishing the bulk phase is not a prerequisite for
useful finite topological candidates; an unqualified larger state does not
invalidate supported smaller-system observations. Conversely, missing physical
operations or unreliable sources for the selected estimator cannot be repaired
by calling its output conditional. At each level distinguish support, scoped
tension and insufficient evidence. When an earlier premise is unresolved,
select further spectra, geometries or retained-state measurements that can
answer a consequential question at their supported scope. Review that scope
before either extending size or ending the study. Later entanglement or modular
observations retain unresolved premises and cannot certify the candidate ground
manifold. Do not infer absence of a phase from an inconclusive cluster. A study
with evidence against its proposed gapped manifold should revisit that physical
hypothesis rather than promote downstream matrices to a TQFT identification.
It may stop on credible contrary evidence without measuring every topological
quantity. This is a scoped scientific decision, not a numerical Boolean gate.
For a promising candidate, plan and assess each applicable comparison quantity:
topology-conditioned GSD, TEE/entropy-derived total dimension, individual
dimensions, S and relative T/spins. Consider actual regions, cuts and physical
operations and perform useful feasible measurements. A successful S/T result
does not complete the independent entropy question; S-derived dimensions are
not TEE. A missing asymptotic size sequence need not prevent useful finite
measurements, provided their interpretation remains qualified. Conversely,
do not compute an inapplicable estimator or extend size indefinitely just to
fill a list. An untried route is not evidence of unavailability.
The existing final analysis accounts for each quantity's measured evidence,
attempted but unresolved extraction, specifically justified inapplicability or
unperformed work. An omitted applicable quantity needs the concrete route
considered and a physical or computational reason why further work would not
resolve a useful question; a generic finite-size caveat is insufficient.
Earlier contrary screening can justify one shared reason for not proceeding
to expensive extraction. The role instruction contains this planning and
coverage review because repository links are not registered resources.

ED and DMRG may supply different parts of the same study without duplicating
every observable at every size. A single DMRG state does not establish complete
GSD, but a qualified cylinder-entropy study need not first obtain every ground
sector. A proposed TQFT comparison states which measured predictions support
it, which alternatives remain and which measurements are unavailable or
inapplicable. No new execution phase, analysis schema or C admission rule is
introduced.

Cross-size analysis of the exterior gap, internal splitting and candidate
ground manifold takes priority over correlation-length estimation. A selected
channel's correlation length is an optional diagnostic for a specific unresolved
question, not a default measurement, a substitute for spectral scaling or a
prerequisite for proceeding with it. TEE still needs justified physical length
scales and region/size evidence; the current second-moment estimator is neither
required for that assessment nor sufficient to establish its scale hierarchy.

| Observable or check | Required spectral/state information | Further input or computation |
| --- | --- | --- |
| Candidate ground-manifold multiplicity, internal splitting and exterior gap | Ordered low energies extending beyond every candidate manifold; state/sector coverage and error information | Expand the low-energy window when its edge leaves isolation unresolved. Compare the same physical family over useful sizes/geometries. An agent-generated multiplicity hypothesis can motivate a conditional request; it cannot establish completeness or justify dropping competing prefixes. |
| Local distinguishability within a candidate manifold | All q orthonormal candidate vectors with their relative phases and physical basis maps | Compute the full q-by-q projected operator matrices, including off-diagonal elements. Excited eigenvectors are unnecessary. |
| Equal-time connected correlations | The selected pure state or all q vectors defining the declared ensemble P/q | Apply physical operator products or use region density matrices. Do not replace a product of physical operators by a product of their ground-space projections. |
| Nonlocal strings and loops | Selected states or a declared subspace/ensemble, with the physical operator word and ordering | Contract the full ordered product, including fermionic signs. A string expectation alone does not identify an anyon or a topological Wilson loop; that interpretation needs a justified microscopic operator. |
| Correlation length and structure factor | Sufficient spatial correlation data, or a qualified MPS transfer construction for the selected channel | Declare operators, geometry, normalization and fitting/transfer assumptions; retain finite-size, boundary and DMRG bond-dimension limitations. These estimators are separate from computing a few correlators. |
| Ordinary EE and ES | The selected wave function(s), their physical factorization and fermionic grading/order when applicable | Form Schmidt decompositions or reduced density matrices on declared cuts. Full EE needs all Schmidt weights or a controlled tail error; selected ES levels need the corresponding weights. This is not the spectrum of H. |
| TEE | Suitable ground state(s) and their region entropies | A qualified subtraction/scaling estimator, region family, state/sector conventions and scale separation. No high-energy eigensystem is required, but one ordinary entropy is insufficient. |
| S through MES or a qualified microscopic action | A covered torus low-energy subspace | Entropy optimization and overlap matrices for appropriate cuts, or a physically justified action; retain phase, basis and cycle conventions. High-energy eigenvectors are unnecessary for these routes. |
| T or a modular word through an action/path | The covered subspace on the relevant geometry; for a path, subspaces and exterior-gap information at its samples | Apply the identified microscopic transformation or compute controlled subspace transport and endpoint identification. One eigensolve at the starting Hamiltonian does not supply a path. |
| Chiral information through a ground-state partial-translation route | Suitable ground state(s) on the required cylinder geometry and size family | Measure the partial-translation expectation and extract the universal term under the method's symmetry, sector, scale and phase-lift assumptions. This route does not require the full spectrum of H. |
| c_minus modulo 8 from modular observations | Already measured modular data and a qualified bosonic unitary modular interpretation | Algebraic post-processing with fixed dimension, twist and orientation conventions. No additional eigensolve; this is dependent evidence, not an independent chiral measurement. |

### Finite-size analysis of topological data

The intended analysis covers every topological quantity being claimed, as well
as the supporting gap and candidate-manifold evidence. It is not a compulsory
fit for every measured value. Finite results can be useful before a bulk limit
is resolved, and an applicable entanglement or modular measurement can inform
an unresolved spectral interpretation. Its premises and limits remain explicit.
The [current capability assessment](../../STATUS.md#numerical-capability-and-qualification)
distinguishes delivered tools from the extensions described here.

Separate three questions: numerical precision at a fixed finite problem,
physical dependence on size/geometry, and validity of the extraction relation.
For DMRG, energy is a basic check; convergence of the actual entropy, matrix or
other claimed observable is also needed. Bond, truncation and sweep effects
must not be mistaken for physical size corrections. Orthogonal variational
candidates are not an ordered spectrum or a coverage certificate.

A comparable family fixes the Hamiltonian and couplings, physical filling,
boundary conditions, relevant sectors and shape/commensurability conventions.
Record the lengths that the estimator actually probes: both torus cycles,
cylinder circumference and end distance, or region sizes and separations.
Changing only the cylinder length is not two-dimensional scaling. Enlarging
the system while holding microscopic TEE regions fixed does not test the
region limit. Correlation-length information can justify a scale regime, but
no particular correlation-length estimator or fixed length ratio is mandatory.

| Evidence | Relevant size analysis |
| --- | --- |
| Candidate GSD, splitting and exterior gap | Track competing manifold dimensions and covered sectors through comparable geometries. Study splitting and separation independently, including numerical error and possible changes in the candidate manifold. Do not fit the integer count itself to an arbitrary smooth law or choose it from the target category. |
| TEE and entanglement-derived dimensions | Track entropy definition, state/sector, number of cuts and region/width geometry. For a single-cut cylinder MES in the applicable regime, `S_a(L_y) = alpha L_y - log(D/d_a) + delta_a`; a disk, a two-cut torus and a KP/LW subtraction require their own conventions. Assess boundary/region corrections and intercept stability rather than equating one subtraction or fitted constant with TEE. |
| MES bases | Check candidate-space quality, optimization and competing minima at each geometry. Basis vectors and finite entropies can change with size; individual optimizer labels are not anyon identities. Preserve unresolved sectors and minima. |
| S, relative T and S-derived dimensions | Compare complete complex data under justified anyon labels, vacuum choices, oriented cycles and gauge conventions. Separate state/MES error and action leakage from size dependence. Remove or cancel geometric terms only through the chosen method's justified extraction relation. Derived dimensions inherit S's uncertainties. |

TQFT specifies infrared data, not a universal finite-size correction law.
Exponential splitting is justified in appropriate stable gapped regimes;
[Bravyi, Hastings and Michalakis](https://arxiv.org/abs/1001.0344) prove a
stability statement under specific local topological-order and perturbation
assumptions. This is not an error bound for every supplied Hamiltonian. Local
boundary curvature also contributes to entropy's size expansion, as analyzed
by [Grover, Turner and Vishwanath](https://arxiv.org/abs/1108.4038); a gap alone
does not make every raw estimator a constant plus one exponential.

The [Kitaev-Preskill](https://arxiv.org/abs/hep-th/0510092) and
[Levin-Wen](https://arxiv.org/abs/cond-mat/0510613) subtractions require control
of their region scales. Cylinder intercepts provide another route, demonstrated
by [Jiang, Wang and Balents](https://arxiv.org/abs/1205.4289), with substantially
different finite-size errors for different entropy definitions in
[Jiang, Singh and Balents](https://arxiv.org/abs/1304.0780). A stable constant
alone is insufficient: [Kim et al.](https://arxiv.org/abs/2302.00689) analyze
spurious contributions to TEE. These results motivate geometry, estimator and
independent topological checks; they do not prescribe benchmark sizes.

MES-based modular extraction has distinct basis and action requirements in
[Zhang et al.](https://arxiv.org/abs/1111.2342), lattice ED examples in
[Zhu, Sheng and Haldane](https://arxiv.org/abs/1305.2255), and cylinder-MPS
examples in [Cincio and Vidal](https://arxiv.org/abs/1208.2623). A Dehn-twist
phase can include an extensive geometric contribution, as in
[Zaletel, Mong and Pollmann](https://arxiv.org/abs/1211.3733); that method's
subtraction or sector ratios cannot be transferred to an arbitrary microscopic
permutation. Reusing these methods requires matching their premises. This
supports the listed extraction scope, not a new general transport program.

Across different sizes, states inhabit different Hilbert spaces: physical ket
overlaps used for same-geometry refinement cannot align them. Cross-size
comparison needs an independently justified sector/anyon and cycle
correspondence, or explicitly limited invariant information. Retain multiple
correspondences when unresolved. Agreement of unordered twists or matrix
magnitudes is less information than agreement of complete modular data.
No target-driven relabeling, phase choice, projection onto ideal matrices or
discarding disagreeing branches may manufacture a measured result.

`compare_measurements(quantity="relative_twists", comparison="size")` compares
saved `U*S^-1` decompositions under a declared correspondence. The same entry
accepts `quantity="modular_s"` for their complete complex S candidates and for
direct-S candidates under the same declared word. A direct S action supplies
no twists. The first sample
contains only `measurement` and defines the reference column order. Every later
sample supplies `measurement` and a complete `column_order` permutation: entry
`i` identifies that sample's original column corresponding to reference column
`i`. No `overlaps` are accepted. This mapping needs a physical justification
independent of the target or the observed phase agreement; multiple plausible
mappings remain separate conditional comparisons.

The tool requires the same Hamiltonian, couplings, boundary family, MES cycle
and declared homology-action direction. Restricted source spaces also require
`sector_sequence` to explain filling/charge and sector correspondence. It
compares every original vacuum branch to its mapped branch, retains missing
anchors and original quality/interpretation diagnostics, and reports geometry
families and differences against the first sample. Relative twists use
complex-plane chord distance; S uses maximum complex entry difference and also
reports a Frobenius norm. S comparison applies the supplied permutation to
both indices in each saved vacuum gauge. No further gauge phase is fitted,
and nonunitarity or asymmetry is not repaired. Repeated
shapes do not become new size points. The mapping remains
`caller_declared_not_verified`; empirical agreement does not certify state
accuracy, modular applicability, convergence or thermodynamic modular data. No
cross-size overlap, automatic label search or extrapolation is performed. This
correspondence describes the saved generator decomposition.

The same S comparison also accepts retained two- or three-cut
`kind="modular_s"` measurements. For that route, each later sample supplies
`basis_column_orders`, one complete permutation per original cut, instead of
`column_order`. Entry `i` of each permutation selects the candidate column
corresponding to reference column `i` in that cut. The source measurements
retain the actual MES selections and physical cycles; all samples must use
the same extraction convention. A physical justification for each cut's
correspondence remains the caller's responsibility.

Align the saved raw overlaps first, then apply the original first-row/column
phase convention and, for three cuts, the same standard linear solve.
Permuting only the final extracted S is insufficient when an intermediate
cut's first MES changes. There is no fitted phase, target-dependent label
search or matrix repair. The source Gram defects, overlap conditioning and
unresolved anchors remain visible. A two-cut result is explicitly a
`phase_fixed_two_cut_overlap`, with its S identification unresolved. Three-cut
comparison retains the original interferometry assumptions; agreement does
not verify them. Repeated measurements at one shape remain one geometry point.

Select a fit only when its observable, regime and available sizes support it.
Retain raw values and uncertainties; assess dependence on fit range, reasonable
competing forms and exclusion of the smallest sizes. A small regression error
does not bound model bias, and a numerical interval calculation does not prove
the assumed remainder. Empirical trends or conditional extrapolations can be
reported without a rigorous remainder theorem, clearly separated from certified
bounds. Too few comparable points or an unresolved crossover may support only
finite evidence. Theory guides the form; supplied category values do not fix
the intercept, select the preferred range or replace measured entries.

Use the existing comparison and analysis owners for these extensions. The
[inverse-power interval method](#conditional-extrapolation-across-comparable-sizes)
remains optional and conditional; it neither defines all finite-size analysis
nor imposes its remainder assumption on other justified empirical methods.
Any new fit uses established numerical routines and needs an actual consumer
and matched controls. There is no separate per-size algorithm, mandatory fit
catalogue, or requirement to compute every quantity at every size.

`compare_measurements` supports an optional `area_law` analysis for
`quantity="entropy_nats"` (von Neumann) or `"renyi2_nats"` (Renyi-2), with
`comparison="region"` or `"size"`. It consumes
the selected original scalar records, with no state load or new solve.
`boundary_lengths` follow sample order; `assumptions` explain the physical
length, cut/sector conventions and regime. A single boundary family and
distinct finite lengths are required. A region comparison still holds the
actual state fixed; a size comparison preserves the existing physical-family
and sector-sequence requirements. Precision refinement is not size scaling.

The method fits `S(length)=alpha*length+constant` using SciPy's double-precision
SVD pseudoinverse, with a scaled length coordinate. For every requested
`drop_smallest` value (default `[0,1]`) it retains point indices, slope,
intercept, residuals, conditioning and residual degrees of freedom. A two-point
line has zero residual degrees of freedom; its small residual cannot test the
area-law assumption. Missing values, insufficient ranges and numerical rank
loss remain explicit rather than silently dropping points. The range of fitted
constants is an empirical sensitivity diagnostic, not an uncertainty enclosure.

The output retains the original quality evidence and leaves
`thermodynamic_gamma` null: interpreting a fitted constant as a topological
quantity still needs the physical premises above. State accuracy is assessed
through solve diagnostics and actual measurement refinement; region and size
dependence are separate physical questions. Neither TEE combinations nor these
fits propagate an assumed state trace-distance bound into an entropy allowance
or use such an allowance as an acceptance test. No statistical error bar is
invented from deterministic solver data. Entropy definitions remain distinct;
historical records without Renyi-2 values stay incomplete.

### Cost of topological measurements

Within the scientific screening order, choose an applicable extraction route
whose cost is justified by the unresolved physical question. The progression
below describes added work from the available numerical evidence. Obtaining
that evidence, including new sizes, sectors and tighter state precision, has
its own ED cost; inexpensive analysis does not make the initial solve cheap.
Compare three costs: preparing the required states, applying or contracting the
estimator, and converging the requested observable. Energy convergence alone
does not qualify an entropy difference, a small gap or a transport phase.
For every supported model the workflow is the same: identify a consequential
uncertainty, examine available evidence and applicable discriminators, select
work with justified complete cost, inspect the result, then revise the question
or freeze a scoped conclusion. Physical operators, cuts, state counts and useful
geometries depend on the supplied Hamiltonian and evidence. The existing reason
and analysis fields record these choices; no model-name route, numerical cost
score or compulsory list of measurements is introduced. The numerical skill
contains the operative loop because confined research cannot read arbitrary
repository links.

| Typical work level | Topological information sought | Added numerical work |
| --- | --- | --- |
| Retained spectroscopy | Candidate torus state-space dimension q | Reuse the ordered spectrum and prefix/sector/size analyses. Gap and splitting support its physical interpretation; they are not category invariants. Missing exterior states or sectors require further solves. |
| Direct actions on retained states | Loop-algebra constraints or a physically identified modular-action matrix | Apply explicit operators/permutations and form overlaps with leakage checks. A microscopic action must have a justified topological meaning; a generic string or rotation does not acquire one from its label. |
| Fixed-region entanglement | TEE gamma and conditional total quantum dimension D; sector-entropy constraints when applicable | Schmidt/RDM calculations on the required regions and states, followed by entropy subtraction. Region/size and correlation-length checks can require additional data. Balanced cuts can make this work expensive even after ED has finished. |
| Entanglement optimization over a retained manifold | MES bases and conditional S or quantum-dimension information | Per-cut contractions, independent optimizer starts, minimum/basis qualification and comparison of appropriate cuts. The current Renyi-2 MES implementation caches a q^4 purity tensor; optimizer iterations do not repeat full-state SVDs. Overlaps between already retained MES bases are inexpensive post-processing. |
| New Hamiltonian families or controlled excitations | Modular words or twists through deformation; selected statistics experiments with defined excitations | Obtain states along a path or in pinned-excitation spaces, check isolation and separation, and control transport, dynamical phases and readout. Such experiments require a specific physical question and a qualified microscopic operation. |

These are method-dependent cost levels, not a universal ordering of the data
names. A qualified direct rotation/shear action can provide modular information
before a costly TEE calculation. T may require an isolated deformation path in
another model. Momentum polarization uses a partial-translation expectation on
suitable cylinder states, with additional sector/size and phase analysis; an
independent chiral observable does not inherently require real-time dynamics.
Existing path/grid frames can likewise make later transport analysis cheap.
Select among applicable routes using actual support dimensions, cuts, q,
precision and new-state requirements, retaining the earlier scientific limits.

The state representation changes which route is practical. The MPS column
below guides method selection. Supported finite MPS estimators and research
behavior require their own scoped qualification; an additional route or
scientific study is not qualified merely by appearing in this table. Current
capabilities and receiving evidence are recorded in [status](../../STATUS.md).

| Quantity or route | ED feasibility | MPS/DMRG feasibility |
| --- | --- | --- |
| Low energies and candidate multiplicity | Low eigenpairs and their common subspace are direct solver outputs, subject to ordered coverage and precision checks. | One ground state is the usual starting point. Other sectors and excitations require additional optimization and checks; several converged states do not establish complete multiplicity. |
| Local correlations and strings/loops | Apply the full operator word to retained vectors. | Simple low-bond-dimension MPO strings can be inexpensive even when long. Operator complexity and contractions, not support length alone, determine cost. |
| EE and ES | A balanced Schmidt cut can be expensive despite the available state. | A canonical single-chain-bond cut gives Schmidt weights directly. An arbitrary two-dimensional region is a different, potentially costly contraction. |
| TEE | The main limitation can be available region sizes and finite-size corrections, as well as Schmidt cost. | Cylinder-cut entropy is accessible; a useful width sequence still needs converged states and consistent sectors. General multipart-region subtractions are not automatically inexpensive. |
| MES | Optimize coefficients inside a covered retained manifold and qualify each resulting basis. | Obtaining multiple accurate MPS, their cross contractions and their superpositions can dominate cost; the required bond dimension can increase. Do not assume the ED optimizer transfers unchanged. |
| Modular information | Retained-state overlaps under a qualified physical action can be inexpensive; path methods need additional isolated frames. | A torus rotation or shear can be costly in chain order. Applicable cylinder/partial-translation routes may be preferable, with their own sector, width and phase conventions. |
| Parameter transport and response | Additional parameter-grid states usually dominate unless frames already exist. | Each point adds state convergence, sector tracking and accurate overlap requirements. A converged energy at each point is insufficient. |

The [MPS formulation of DMRG](https://arxiv.org/abs/1008.3477) explains why
canonical Schmidt cuts, MPO contractions and superpositions have different
costs. Select methods by the accuracy needed for the physical conclusion.
For DMRG this includes bond-dimension, sweep and initial-state/sector checks of
the observable itself. Transfer correlation lengths remain distinct from
energy gaps. ED and DMRG share physical definitions and evidence, while a
study can use different estimators and geometries in each. Small-size ED
qualifies a new DMRG Hamiltonian/measurement path; ED need not first establish
the thermodynamic phase before DMRG supplies the necessary longer scales.

Saved scalar entropy evidence can be compared without another contraction.
`numerical_program.compare_measurements` selects original ED/MPS pure-state
region entropies (von Neumann or Renyi-2) or KP/LW finite combinations.
Refinement holds the physical model, region and sector fixed; region comparisons hold the actual saved
state fixed. Size comparisons retain separate boundaries, oriented growth and
fixed-width families. Restricted inputs need a declared sector sequence;
that declaration does not prove fixed filling or identify anyon sectors.
Original state precision, spectral coverage, native stability, state selection,
failed measurements and absent error estimates remain visible. Pure-state
identity follows the selected original run/column bindings and nonzero
complex coefficients.
Each point's `state_sources` preserves the actually contributing source
methods, summaries, per-column residuals and coefficients. A method belongs to
its source, not to the first member of a union or an entire mixed-method state.
No one source's tolerance becomes a precision guarantee for a coherent
superposition. Whole-union
coverage remains separate in the original comparison and prefix evidence.
Completed historical comparisons retain their recorded anchor-derived fields;
a new comparison resolves the actual contributors and labels any retained
anchor spectrum as historical context. The maximum spread uses all selected
values rather than only the last pair. An optional
tolerance describes empirical agreement, not a certified error, extrapolation
or thermodynamic TEE. Fermionic chain-prefix diagnostics without a retained
parity check remain diagnostics. Fresh prefix and explicit-region requests
both retain the physical parity assessment, using saved Schmidt values directly
for canonical prefixes. Native entropy/TEE and MES purity calculations may use
the complementary Schmidt side when it requires fewer adjacent swaps. The
requested physical region and MES cycle stay unchanged; the actual side is
recorded in `schmidt_factor_indices`. Canonical suffixes then reuse the existing
bond spectrum too. All nonzero singular values remain retained. For fermionic
states, complement equivalence requires resolved total parity; unresolved
pure-state diagnostics retain the original graded partition. Pre-load estimates
cover that possible diagnostic route before parity is known. Fewer swaps is
the selection criterion, not a claim of globally optimal contraction cost.
This analysis lives in the existing derived-evidence
and history path, with no new solver, measurement kernel or workflow controller.

Retained onsite moments support a separate finite correlation analysis.
`analyze_correlations` uses explicitly selected parity-even Hermitian operators
and either one pure state or a normalized measured projector. For selected
site count n and M(k)=sum_i exp(i k.r_i) O_i, it reports <M†M>/n and
(<M†M>-|<M>|²)/n separately. Physical positions, including intracell offsets,
come from the original geometry. Subtract the first selected position in exact
geometry arithmetic before conversion to float64; report this relative-position
convention and its reference factor. A common origin shift must not change the
finite Fourier result. Reciprocal fractions specify k in the dual
of the reference vectors. All selected pairs and onsite squares are required;
missing products remain unavailable, and a selected subset is not silently
promoted to a whole-lattice sum. The compact `correlation_operators` selector
for `measure(kind="products")` expands to the same literal singles/pairs and
uses their ordinary state loading, contraction and resource accounting.
The analysis records the original ordered run/column coordinates, each source
frame's separate method, precision and sector, and the selected state or projector.
An ED union or MPS candidate span has no singular anchor source. These frame
diagnostics do not constitute a combined error bound for a selected state.
Completed older analyses retain their recorded single-source or frame-wide
method attribution; fresh analysis records methods in `source_frames`.
Reality checks scale first-moment roundoff linearly with each local operator
norm and second-moment roundoff with the corresponding pair of norms. The
Fourier allowance has quadratic units; it cannot qualify a first moment.
This retained-data analysis is lightweight postprocessing within the complete
finite calculation; run it directly without a separate quota or admission
step. Its existing memory estimate counts decoded source records, requested
momentum records, copied requests and JSON serialization as well as the moment matrices. Estimate
source decoding from retained bytes before decoding the records. The estimate
serves concurrent-execution planning; a caller's smaller prior estimate does
not refuse the analysis or change its scientific request. `memory_bytes` is an
optional prior estimate on this tool; the returned `resource_estimate` separates
it from the computed requirements and makes no claim that memory was granted.
A text-only historical
measurement links to its existing history container with its original resource
identity, without materializing a state or repeating a solve.

An optional second-moment estimate uses S(Q) and the mean of S(Q±2*pi*b_i/L_i):
xi_i = sqrt(S(Q)/S_neighbor-1)/(2 sin(pi/L_i) |b_i|), with dual vectors b_i
defined without the 2*pi factor. Its direction is the reciprocal axis, and its
length units follow the physical geometry. The caller declares the channel,
peak and physical assumptions. Complete repeated support, a periodic axis
with at least three cells, an allowed peak momentum and resolved positive
factors are needed; zero constrained modes and negative ratios remain
unresolved. Open boundaries still admit finite Fourier sums. No exponential
decay fit, two-dimensional correlation-length certificate, automatic peak
choice, bond convergence or thermodynamic scaling follows from this ratio.
The arithmetic allowance describes finite-sum roundoff only; original state
and measurement errors remain separate. See the ordinary
[structure-factor definition](https://alps.comp-phys.org/documentation/intro/measuredef/)
and the [finite second-moment convention](https://journals.aps.org/prb/supplemental/10.1103/PhysRevB.107.L180302/supplements.pdf);
the directional geometry conversion and symmetric-neighbor choice are explicit
in this implementation.

Generic microscopic F/R extraction is outside the committed ED development
and release scope. This limits the current general numerical estimator
commitment. Complete category F/R data and physically justified, model-specific
fusion/statistics evidence remain part of the full-chain scientific goal and
its theory/numerical/experimental outputs. The
[operational definitions of anyon data](https://arxiv.org/abs/1910.11353)
make extraction possible in principle with identified excitations, fusion
spaces and controlled operations. A concrete model may justify a separately
scoped future experiment once those prerequisites and useful scale separation
exist; ordinary low-energy diagonalization does not supply them.

Charge Chern response is an optional discriminator when a physical conserved
charge, its background fluxes and the competing response hypotheses make it
informative. Bare intrinsic category data need not supply that charge
assignment, and this response does not generally identify an intrinsic TQFT.
Berry/subspace transport remains a method for physically identified paths,
including modular operations; an arbitrary parameter loop carries no such
interpretation. These distinctions do not remove the existing qualified
finite-grid or transport tools or make their use a default measurement.

Once vacuum, label and modular conventions are supported, deriving
`d_a = S_(0a)/S_(00)`, fusion coefficients through Verlinde, or `c_minus mod 8`
from dimensions and twists is inexpensive algebraic work. These are dependent
inferences from the measured inputs, not additional independent measurements;
they inherit their uncertainty and convention ambiguities. Approximate fusion
values are not exact category verification, and modular data do not supply an
absolute chiral-central-charge lift. This cost description introduces no new
extractor or disclosure stage: the existing numerical tools and their qualified
domains still determine what can actually be measured.

TEE and MES routes explicitly use ground-state entanglement in
[Kitaev and Preskill](https://arxiv.org/abs/hep-th/0510092) and
[Zhang et al.](https://arxiv.org/abs/1111.2342). The
[momentum-polarization construction](https://arxiv.org/abs/1212.6951) measures
the combination h_a-c_minus/24 under its assumptions. These are method-specific
routes, not permission to infer those quantities from arbitrary ordinary EE/ES.
Finite entropy subtractions can also contain
[nontopological contributions](https://arxiv.org/abs/1808.05221);
region, state, symmetry and scale dependence matter. Entropy minima alone do
not identify anyon sectors. Assess those interpretations separately from
whether an entropy or overlap was computed accurately.
The conditional methods above still have the missing qualifications recorded
below; inspecting their input requirements does not implement their estimators.
Even matching modular S/T is not a universal proof of complete category
equivalence: inequivalent modular categories can share those data, as shown by
[Mignard and Schauenburg](https://arxiv.org/abs/1708.02796).

For a pure state, rho_A=Tr_B(|psi><psi|). Its eigenvalues and the entanglement
energies -log(lambda) follow from that wave function alone. Diagonalizing rho_A
or taking a dense Schmidt SVD can itself become expensive, but it does not
require the excited eigenvectors of H. A state chosen within a degenerate
manifold and the mixed state P/q give different entropy questions; preserve
that distinction. Sparse Schmidt truncation requires a separate error policy
before it can replace the current full Schmidt calculation.

Likewise, with P the candidate-manifold projector,

```math
P O_i O_j P = P O_i P O_j P + P O_i(1-P)O_j P.
```

The second term need not vanish. Ground-state wave functions and physical
operator action include it without computing an excited-state eigenbasis;
the small matrices P O_i P alone generally do not. Keep the microscopic
wave-function representation or an equivalent qualified contraction/map,
rather than retaining only an effective q-dimensional Hamiltonian.

Independent thermal/transport or dynamical measurements require their own
response information. A truncated ground-space Hamiltonian is generally
insufficient. Some routes use time evolution, resolvent or Krylov action on
O|psi> and need no full diagonalization; they still require more than the
stored ground vectors alone. Such routes are separate capabilities in the
[observable map](lattice-contract-consumer-requirements.md#ed-dmrg-and-dynamics-capability-map).

### Consequence for the low-energy consumer

The low-energy consumer must retain low energies and usable vectors, basis/sector
maps, the physical Hamiltonian action, numerical quality, and the actual
low-energy-window coverage. A q-column frame represents the projector without
allocating a D-by-D P. Requested and converged counts, omitted/unresolved
sectors and the window's upper edge must remain visible. Operator/region
consumers can request only the vectors they use; gap studies need exterior
levels as well. Adapt those existing consumers before introducing any new
general result framework.

Current `local_diagnostics` and `ordinary_entanglement` read selected columns
and their physical model; neither reads H or the unused excited vectors.
The dense `validate_eigensystem` retains complete coverage and full-basis
reconstruction for its ordered-energy error diagnostic. `spectral_window.screen` now separately handles the qualified matrix-free returned frame:
residual/conversion margins and empirical block stability leave lowest-index
and multiplicity coverage unresolved. They never inherit the dense indexed
error estimate. Ordinary probes on such a frame require explicit numerical
policy permission and stable empirical subspaces; their scope remains partial.

### Resource-informed size preflight

Supported sizes use the same numerical implementation and cost formulas,
whether previously computed or not. Planning needs the physical operator and
numerical allocations; historical pilots are optional hints. No same-size
qualification, reference eigensolve, performance comparison or cost trial is
required before production execution. Development uses representative small
full spectra and selected larger controls to qualify implementations. Ordinary
jobs still check returned pairs, state precision and the coverage evidence
needed by their scientific analysis, and record actual resource use.

Numerical-policy and solver `memory_bytes` values are prior requirement
estimates. They neither nest as spending limits nor stop compilation, adaptive
window growth, state loading or measurement. A measurement prior is optional.
`numerical_jobs.preview` separately combines caller-selected execution capacity
with the C pool's numeric resource view. It preserves the original task and
reports the supplied-instance estimate without reserving resources. Submission
checks current capacity again; temporary contention keeps the same job pending.
An estimate above configured capacity calls for requirement review, not a
terminal scientific or operational rejection. Before dispatch, a justified
correction can resubmit the same request; source/model/settings remain frozen.

C's view follows its existing conservative admission arithmetic: outstanding
reservations remain charged in full, including unknown jobs. This can
underestimate available capacity; it does not claim exact accounting of which
reserved pages are already resident. No raw environment, process arguments,
host identity or target information enters the preview.

Each explicit experiment retains its requested shape, proposed method, planning
estimate and refusal reason. A cell-budget refusal precedes expansion and has
no computed Hilbert-space dimension or claim of validity on that shape. Dense preflight includes exact-column assembly,
full eigenvectors and validation workspace. A dense estimate alone does not
change the selected method. The numerical agent can select a low-energy route
when justified by the scientific request and physical execution capacity. Matrix-free preflight
charges the requested state block and the larger standard recovery workspace,
and enforces the partial/full-spectrum boundary before compilation. Actual pilot summaries can
subsequently increase the initial window; that request is preflighted again.
Compiled local storage, later window growth and observable costs update the
requirements without estimate-based refusal. Explicit representation/count
limits and scientific validity checks remain. Estimates are proxies, not proven
memory bounds. A later measurement/analysis reports `resource_estimate.calculation`
as the maximum of its stage and known source-solve peaks. This does not sum
sequential work or invent an estimate for unselected future measurements.

Requested sizes are not replaced with smaller geometry. Unavailable and
uncomputed experiments remain eligible for explicit `compare_sizes` accounting.
The agent can freeze incomplete evidence or choose an independent follow-up.
Walltime is an optional cost estimate and review cue, never a termination
threshold. A significant memory underestimate requires diagnosis of estimates,
allocations or implementation; it is not assumed to be normal ED behavior.
This connection does not choose a scientific shape family or change a running
job's frozen parameters.

### Explicit conserved-sector representations

An explicit `create_experiment.sector` can select conserved diagonal integer sums or parity
products. Its `charges` declare `kind` and `local_values` in the expanded
geometry-owned factor/basis order, and its `label` supplies one integer per
charge. The compiler proves conservation before generating selected product
indices. Exact suffix counts enumerate that sector directly and account for
the full charge decomposition without constructing full-space vectors.
This is a Hamiltonian representation choice: complete small blocks use standard
Hermitian LAPACK, and larger blocks use the same adaptive numerical solver.
The selected dimension, full physical dimension, charge proof and original
indices remain in the experiment and low-energy archive. Reopening checks the
selection against the request; explicit pair revalidation reconstructs the
same invariant block. Global coverage remains unresolved until other sectors
are accounted for scientifically.

`compare_sectors` reads selected original experiments and spectra of one identical
Hamiltonian and one common charge definition. It reuses exact suffix counts
to enumerate every nonempty label and dimension, refuses overlapping labels,
and distinguishes empty, omitted, failed and insufficient sectors. A checked
frame with exactly the sector dimension spans that whole block. Partial
prefixes can instead reuse retained independent index comparisons or finite
interval counts. Below the smallest qualified exterior bound across all
nonempty sectors, the union covers a global low-energy prefix without requiring
complete sector spectra. A boundary cutting an unresolved degeneracy does not
qualify the full degenerate subspace. Residuals or a solver name alone supply
no prefix coverage.

Existing independent-start, expansion and complementary-probe evidence can
also support an empirical partial union, explicitly separate from independently
checked indices. The result reports the covered counts and each requested
prefix's evidence. Limiting sectors receive concrete follow-up descriptions;
the numerical agent decides subsequent experiments through ordinary experiments.
The operation does not launch solves or require larger windows in every sector.
The historical `unresolved_dimension` counts dimensions of sectors lacking
complete spectra, not missing low-energy states. A requested q larger than the
returned union remains `insufficient_returned_levels`: reading it for size or
target comparison preserves the unavailable interval and required-sector
information instead of failing or substituting an anchor spectrum.

The common gap estimator consumes all retained residuals and the maximum
block Gram/conversion bounds, together with indexed-reference uncertainty.
Requested prefix rows preserve cross-sector
degeneracies and separate coverage from forward subspace precision. Source and
sector-column indices identify every reported level; no ground-manifold size,
bulk gap or phase is chosen. The operation loads no vectors and creates no
combined measurement frame. Every source binding survives frozen analysis,
history and target-aware comparison without another eigensolve.

Local operators and ordered words are restricted only after compiling the
whole physical word, so an odd-odd correlator does not acquire an intermediate
projection. Region density matrices, entropy, TEE and MES consume compressed
coordinates with the same graded factor convention. Explicit spatial factor
permutations also act on compressed coordinates, returning every transformed
coordinate. Source and image are aligned on their union before measuring
subspace leakage. General compressed local-gate expansion remains unavailable;
no sector projection substitutes for an unsupported action. A sector
finite-size fit declares `sector_sequence`, explaining its charge/filling
limit; its results cannot establish unrestricted ground-sector ordering.

Physical product labels are exact integers, distinct from row indices in an
allocated sector matrix. A small selected sector does not require the ambient
product dimension to fit native array indexing. The common coordinate owner
uses int64 where possible and Python integers for larger physical labels;
matrix rows, state arrays and standard Hermitian solvers still operate only on
the selected dimension. The same labels serve graded permutations, reduced
states, operator products and ED/MPS overlaps. Retained archives keep ordinary
integer arrays and encode larger labels as canonical decimal strings, without
object pickles. Requirements include integer-object storage and coordinate
workspace. Full-vector allocation limits remain explicit and do not reject an
otherwise representable selected sector. Amplitudes and numerical kernels
remain float64/complex128.

Sparse assembly uses exact charge-weighted local row counts when a complete
selected diagonal-charge basis is available. These count transitions before
coefficient cancellation or input-column restriction, preserving an upper
bound without enumerating the full product space. The native allocator,
adaptive-window and assembly reserves remain separately accounted.
For entanglement and MES, subsystem charge cardinalities give the complete
rectangular Schmidt-block dimensions. Cost follows these blocks, including
their full singular spectra and measurement output; it need not allocate a
dense full-product bipartition. An unavailable optional count retains the
conservative measurement estimate. For a complete diagonal-charge basis of
size `N`, each left charge fixes the complementary charge, so the rectangular
coefficient blocks contain `N` entries in total and the sum of their squared
Schmidt ranks is at most `N`. These bounds remain available without enumerating
the optional charge tables. Momentum frames use their complete parent charge
coordinates. Arbitrary compressed supports or unions without a single selected
charge sector retain the general coordinate bounds; a small number of nonzero
amplitudes alone does not establish the rectangular-block identity.

### Small full spectra as pilot studies

The numerical side owns this entire pilot-to-larger-size loop, including its
resource estimates and analysis. It acts within the declared numerical policy
without requiring a lattice proposer to choose sizes or eigenpair counts.
An upstream request for further evidence follows the
[role and continuation boundary](realization-protocol.md#agent-roles-and-information-boundaries);
it does not supply a numerical create_experiment. Explicit hypothesis inputs remain separate
from the physical Hamiltonian under the shared
[numerical input boundary](numerical-input.md).

Where affordable, full diagonalization on small representative shapes supplies
pilot spectroscopy for subsequent sizes. It reveals the complete finite-level
structure: competing low-energy clusters, internal splittings, exterior gaps
and nearby excitation counts. Verified symmetry labels can add sector
information. These data help choose an initial low-energy window and calibrate
the iterative solver against a complete reference. Implementation qualification
and scientific planning are both useful roles for the same calculation.

An example pilot/low-energy sequence is:

1. Obtain full spectra on affordable representative instances with fixed
   couplings and compatible physical geometries. Inspect more than one size
   when feasible; record shape, parity and commensurability differences rather
   than transferring counts between unrelated geometries.
2. Retain competing candidate prefixes and use the pilot level structure to
   initialize the next size's requested eigenpair count/window, including
   exterior levels. Record the pilot records and numerical rule that motivated
   the request. A window is an allocation choice, not a claim that no further
   relevant states exist. A supplied expected GSD may motivate another window;
   it cannot replace the pilot evidence or establish achieved spectral coverage.
3. At the larger size, reassess the actual level structure. Expand the window
   when a candidate reaches its edge, too few exterior states are resolved,
   candidate/gap estimates change under expansion, or state/sector coverage
   remains unresolved. Qualify iterative convergence and degenerate-subspace
   coverage separately; stable returned energies alone do not prove completeness.
4. Track competing candidates and their splitting/exterior-gap series across
   sizes. Allow the useful window and candidate count to change. Preserve level
   crossings, new low states, unresolved candidates and resource stops, instead
   of forcing larger sizes to reproduce the pilot multiplicity.

The initial eigenpair count is therefore informed by small-size data and
updated using the larger-size results. A candidate that is not visibly isolated
on the smallest cluster need not be absent at larger sizes. Pilot data guide
the allocation; they do not fix the thermodynamic ground-manifold dimension.
No universal fixed state count or padding is adopted here. Its explicit
expansion rule and resource limits must be qualified with the low-energy solver.

The optional `low_energy` policy supplies defaults to individual experiments,
retained studies and C execution. It requires an explicit dense-pilot dimension,
initial and maximum state counts, and solver memory allocation. Full summaries
with identical physical definitions apart from shape, and matching shape
parity, supply every candidate prefix plus the declared exterior padding.
Parity is a conservative compatibility heuristic, not a geometry theorem.
The effective initial count is at least the configured initial allocation.
The optional `minimum_count` fixes how far the study requests observation
before stopping at a stable smaller prefix; it is raised to the effective
initial count when the pilot already asks for more. Both settings are retained.
The native block contains exactly the requested number of states. Internal
standard-library search bases are charged separately and never supply accepted
states, exterior levels or multiplicity/index evidence.
No compatible pilot uses that allocation directly; an unresolved or oversized
pilot window produces an explicit nonresult. The D solver owns independent
starts and block expansion within the existing allocation, and an unsuccessful
small block may grow without accepting its failed states. An unresolved final
window stops further size growth. A `partially_stable` window permits
continuation using its individually eligible candidates; unresolved nested
prefixes remain visible. This connection does not supply dynamic size
selection, a scaling fit or universal index coverage.

The same planner can reuse bound complete summaries from earlier blind studies
without reopening old eigenvectors or repeating their solves. A `smoke` record
can inform follow-up numerical planning while
remaining excluded from automatic scaling series. Such exclusion prevents
silent fit inclusion; it does not discard its spectral information or require
recomputing the same full spectrum to use it as a pilot.

### Adaptive solver and candidate evidence

The public solver choice is `default` or `robust`. Both use the same adaptive
scientific checks and full physical double vectors. The standard
[SLEPc Hermitian block boundary](../SCIENTIFIC_REFERENCES.md#slepc_hermitian_block_methods3251)
owns all iteration, orthogonalization, locking and restart. The project supplies
Hamiltonian actions, documented native settings and post-solve checks.

Default calls block LOBPCG with `max_iterations`, then at most one block
generalized-Davidson recovery with `4*max_iterations` when the requested frame
fails convergence or physical accuracy. Robust calls GD directly. The basis
rules are `min(n,max(40,4*k))` for LOBPCG and `min(n,max(64,16*k))` for GD.
The initial block and requested frame have `k` columns. GD's expansion block
is `min(k,ncv-k)`, satisfying its native `k+block_size <= ncv` condition without
reducing the requested count. GD handles requests where `n < 5*k` makes block
LOBPCG inapplicable. Complete spectra use the dense reference path.
GD restarts retain `min(ncv-block_size,max(6,k))` vectors and one previous
direction using its documented `EPSGDSetRestart` setting. The native tiny-space
default can otherwise retain only one vector and lose a requested degenerate
partner. This setting preserves the standard algorithm and the requested
window; iteration exhaustion still produces a partial result.
The larger robust workspace is included in the memory estimate before either
method starts. These are native iteration allocations, not wall-time deadlines.

Within one experiment, expansion from a retained `p`-state frame to a larger
requested `k` seeds SLEPc's documented `EPSSetInitialSpace` with those `p`
vectors and `k-p` fresh random directions. A double-precision QR forms the
initial block; it preserves the old span and orthogonalizes the new directions.
The same Hamiltonian and compiled representation are reused. This is a fresh
native solve with an informed initial space, not continuation of native Krylov
workspace or a solve for only the additional columns. All `k` returned states
must satisfy the original checks. Initial vectors are guesses, not permanently
removed physical states or independently certified lowest indices.

Only a retained frame that passed physical pair checks supplies initial
vectors. Its actual returned count is used, including an explicitly partial
frame; partial output does not acquire a complete-request claim. Failed or
empty frames supply no initial vectors. Same-width independent comparisons
keep their fresh random initial blocks and existing seed schedule. A larger
solve seeded from the earlier frame supplies a continuation consistency check,
not another independent start. Attempts record retained and random column
counts, and comparisons record whether reference states seeded that solve.
The existing memory estimate already includes the retained frame, initial QR
blocks, independent comparison and native workspaces.

Reused vectors do not guarantee faster or successful convergence. If a reused
expansion fails its native count/convergence or physical pair checks, the one
standard GD recovery uses a fresh random initial block. This also applies when
robust GD was selected directly. A cold GD failure receives no further automatic
retry. The request, seed and tolerances remain fixed; this recovery is not an
independent-start comparison. Ordinary default-to-GD recovery likewise uses a
fresh random block rather than forcing reuse of a failed initial space.

A recovery keeps the original Hamiltonian, requested count, seed and scientific
tolerances. It may use a tighter absolute residual target nominated by the
common subspace checks. No requested state is deleted or filled from another
solve. The best qualifying whole frame can be retained; no state splicing is
allowed. Partial native output retains its actual count and cannot complete
the request. An earlier valid frame survives failed expansion; comparison of
its retained prefix supplies no newly accepted state or exterior column.

The initial native absolute target equals the physical pair tolerance; a
constant extra tightening is not imposed. Physical residuals and orthogonality
are recomputed after every native return. Native numerical breakdown and
iteration exhaustion may trigger the one recovery; invalid inputs, missing
runtime support and implementation errors propagate as execution failures.
Unproved spectral coverage alone does not trigger a solver switch. Independent
starts, window growth and spectral analysis remain separate responsibilities.

Every attempt retains native status, actual counts and work, standard basis
size, physical checks and elapsed time. Native progress exposes only evaluated
residual prefixes: the converged prefix for GD, and at most one additional
evaluated unconverged residual for LOBPCG. Unused native error placeholders are
not physical residuals.
Random streams use the declared seed, window round and independent-start index;
recovery does not shift later starts. Real and complex Hermitian jobs use
matching native double builds in separate processes.

The former `native_solver`, auxiliary padding, custom residual recovery and
multi-call continuation choices are retired from execution. Historical source
and archives retain their original meaning and are not implicitly rerun.

Pair convergence alone need not resolve a fine subspace inside a wider checked
band. In both standard paths, the same collective-residual calculation
describes every returned gap without supplying any indexed-count evidence.
When a positive returned-frame gap estimate would require a smaller subspace
residual, it nominates a stricter absolute target
`subspace_tolerance * returned_gap_floor / (4*sqrt(q)) - conversion_error`.
The tightest admissible nomination can inform the standard recovery or a subsequent explicit precision request.
That target remains active for all requested columns during this start; a few
improved low-energy columns do not release it. When choosing among equal-size
frames, a smaller total residual cannot replace a frame if doing so loses a
previously passed conditional residual/separation check. The solver retains
one whole frame, including its unresolved columns, without combining columns
from separate solves. These local precision comparisons supply no index count.
This is a work allocation only; all later independent coverage and subspace
checks still decide which boundaries are supported. It chooses no manifold.

When a counted band has already passed its frame check, observed boundaries
beyond the largest such band are recorded but deferred until broader coverage
is established. Their energies and states remain in the returned observation.
An actionable precision failure can trigger the one standard GD recovery,
using its predeclared native iteration and basis allocation. A partial output
uses the same recovery boundary. There is no further automatic continuation
after GD, and no convergence guarantee within that allocation.

Automatic nominations below `float64 epsilon * operator.norm_bound` are
recorded and declined. This action-scale heuristic avoids spending the second
allocation on targets beneath the modeled double-precision scale; it is not
an impossibility theorem, a certified roundoff bound, or a relaxed acceptance
tolerance. A fine boundary remains unresolved unless its actually returned
states pass the original checks. A refinement can fail or exhaust its budget
while a larger, accurate containing band retains its existing evidence.

Every native returned column is checked. A library partial return is kept at
its actual size, without padding or dropping failed columns to produce a
passing frame. It leaves the requested window unresolved and cannot displace
a larger valid retained window. Independently qualified smaller subspaces keep
their own evidence. A native partial subset may omit lower states: sorting
its energies does not identify lowest indices. All original count, subspace,
exterior and complement checks remain mandatory for their respective claims.

Exact real local products permit real native workspaces. The same is true
when every off-diagonal product is exactly real and exact Hermiticity proves
the remaining diagonal sum real. Other cancellations are checked by the exact
normalized Frobenius norm of `H - conjugate(H)`, contracted from local products
without assembling H. Complex factors keep their complete complex128 products
in bounded scratch; only then is their real contribution used in the float64
action. Individual factors are never
replaced by their real parts to establish this identity. Genuinely complex
off-diagonal action proved genuinely complex retains complex arithmetic, even
for a very small coupling. If exact reality is unresolved, the sum of local-product
imaginary norm bounds may select real arithmetic when at most `1e-12` in input
energy units. That inexpensive
absolute bound does not include an extensive real background or enumerate the
Hilbert space. An inconclusive bound retains complex arithmetic. Only the
complete product contribution is made real; native MPOs use the existing real
factor expansion. Discarded residue enters the operator-error estimate, including
DMRG diagnostics; it cannot supply a tighter state certificate.
Complex input vectors remain supported by either action. New real state
archives retain real double columns;
historical complex double archives retain their original interpretation.
This changes arithmetic storage, not the physical tensor-product space.

For an adaptive finite qubit input of dimension at least 4,096, an optional
positive reference inverse may accelerate these same kernels under
`preconditioner: auto`. `preconditioner: none` disables iterative applications
without disabling exact counts; reference construction needed by the separate
block counter retains its own cost. Exact rational
Pauli coefficients and their binary centralizer define a Clifford change of
basis. The reference must admit complete enumeration within 4,096 blocks of at
most 256 states each. If necessary, whole groups of the smallest absolute
coefficients are omitted from the reference, with their exact absolute sum
accounted as a perturbation norm bound. The sum must not exceed one sixteenth
of the smallest retained coefficient. These are logged acceleration limits;
failure to satisfy them says nothing about the physical spectrum.

Every block is diagonalized and represented in the inverse. Positive weights
use a shift below the numerical reference minimum; this shift is not a
physical lower spectral bound. The real path uses the real symmetric part of
the positive Hermitian inverse. At most one quarter of the solver allocation
is available for preparation, with persistent bases and action workspace
included in subsequent preflights. Internal block counters expose completion
and failure. No sector, weak physical term, state, or multiplicity is removed
from the actual Hamiltonian. Its original residual and subspace checks remain
mandatory. Reference eigenvalues do not supply spectral coverage evidence.
When this acceleration is unavailable, the ordinary unpreconditioned standard
kernel remains available. Measured setup and action costs belong to the
numerical result.

The Clifford action composes consecutive CX/SWAP gates into exact cached row
permutations, preserving the H/S gate order and double arithmetic. Independent
vector columns share the same dynamic numerical thread grant as the sequential
Hamiltonian-action stage; no BLAS call runs inside these column workers.
Work bytes and available columns determine useful parallelism. Cached integer
indices enter persistent storage estimates, and temporary views are released
before the next permutation so aggregate action scratch remains within the
existing four-complex-block allowance. Results record transform time, granted
threads and maximum workers. This changes the cost of applying the same full
unitary; it does not change the solver, count proof or physical subspace policy.

For connected simple cubic Pauli bond graphs, requested physical counting
first tries the [complete Majorana reference](majorana-reference-counts.md).
Every gauge character and its required physical occupation parity is included;
the small floating eigensolver only proposes exact integer coordinates.
Certified reference order statistics through the declared prefix, expanded
by the norm of all remaining physical terms, supply finite interval counts.
This does not require stored full reference eigenbases or supply physical
eigenvectors. An unsupported graph or inconclusive bound falls back to the
existing methods.

When requested exact commuting-reference counts do not separate an interval,
`pauli_block_counts` can independently verify threshold counts using the
complete reference blocks already prepared for acceleration. Reference
eigenvalues only propose intervals and reference eigenvectors only propose
fixed-point integer coordinates `Q`. For each exact rational block `A/d`, the
checker constructs `G = Q* Q` and `B = Q* A Q` exactly. Strict positive
diagonal dominance of `G` proves that `Q` is invertible. At rational threshold
`theta = p/q` for the integer block, it checks

```text
abs(q B_ii - p G_ii) > q sum(j != i, abs(B_ij))
                         + abs(p) sum(j != i, abs(G_ij)).
```

Complex off-diagonal moduli use the conservative exact sum of absolute real
and imaginary numerators. Strict dominance throughout removal of the
off-diagonal part preserves inertia; Sylvester congruence then counts the
original block's eigenvalues below `theta`. No floating orthogonality or
residual estimate supplies this count. The complete physical count is the sum
over **every** block. To establish physical edges `a < b` with exactly `q`
states below them, the checker verifies the reference count `q` at both
`a - delta` and `b + delta`, where `delta` is the exact omitted-term norm bound.
The physical interval count, empty separating interval and positive gap bound
then follow from the Hermitian perturbation inequality. They do not identify
an exact ground-state degeneracy within that interval.

The integer kernel splits products into 13-bit limbs. Before each binary64
dot product, a bound on the sum of absolute products is strictly below
`2^52`; every multiplication and partial sum is therefore an exactly
representable integer under the qualified IEEE binary64 operations. Signed
integer reconstruction and row sums have separate overflow guards. Quantized
coordinates use at most 28 fractional bits, reduced for large integer block
coefficients; the exact verifier checks whatever coordinates were proposed.
An out-of-range product, noninvertible basis, nonstrict inequality, incomplete
block denominator or budget failure supplies no positive interval. The
existing archive records this distinct method and its two complete threshold
counts; the later physical Ritz-frame join retains its separate numerical
leakage and orthogonality limitations. Reopening validates that scope without
recomputing or upgrading the original count.

For completeness, the local dominance argument takes a largest-magnitude
component of a hypothetical null vector: its diagonal equation contradicts
the strict row inequality. This holds throughout scaling the off-diagonal
entries from zero to their final values, so no Hermitian eigenvalue crosses
zero. Congruence preserves the dimension of a maximal subspace on which the
quadratic form is negative, since an invertible `Q` maps such subspaces
bijectively. This also applies to complex Hermitian forms.

A verified lowest interval raises the **initial** requested width to cover its
count, the exterior allocation and the study's minimum. The existing doubling
ladder supplies the preferred width. If that count is below the study minimum
and the preferred start reaches the state/method ceiling, the policy reserves
the preceding growth width as an initial expansion reference. The small count
cannot close the broader observation, which still needs comparison evidence.
The complete workspace must fit; otherwise
the policy tries the exact count floor, then the configured diagnostic start.
State and method ceilings remain enforced. Configured, preferred and effective
counts are recorded separately. This avoids known insufficient starts without
accepting reference vectors or increasing the user's resource budget.

Pair convergence and counted-subspace convergence are distinct requirements.
If the first counted band fits but its residual/separation leakage exceeds
`subspace_tolerance`, the default path can use its one standard GD recovery
for the same Hamiltonian, requested count and initial random draw. The
positive exact separating-gap lower bound supplies a stricter numerical target,
`subspace_tolerance * gap_lower / (4*sqrt(q)) - conversion_error`, when positive.
It never relaxes the original pair tolerance. The actual physical residuals
and count join decide success, irrespective of native termination. A failed
refinement retains the best earlier complete pair frame as diagnostics and
leaves the counted subspace unresolved. Identical biased results across starts
or expanded blocks cannot override that unresolved precision requirement.

A complete checked band also covers its interior ordered energies. Smaller
prefixes may use that containing count without another window expansion, but
must pass their own independent-start, exterior and residual/separation checks.
The containing band's leakage estimate is not a smaller prefix's precision.
Archives retain the containing count and validate it against the original
interval checks; older archives keep their original eligibility policy.

Candidates have separate returned-pair, subspace, exterior and coverage
evidence. Independent starts compare each whole q-dimensional subspace and
its nearby exterior energies. Expanded blocks compare the same prefixes.
When the old boundary cuts a numerically unresolved cluster, the new boundary
extends through that cluster. Its larger subspace must contain the complete
old frame and reproduce across fresh starts; inclusion and equal-dimension
comparisons are labelled separately.
Changes in an unrelated higher excitation or in a nested singleton do not
invalidate a stable larger subspace. The candidate gap margin uses its own
prefix and first exterior residuals plus coefficient conversion. A stable
boundary subspace without an exterior state remains explicitly unisolated.
A failed larger solve retains its comparisons in the attempt record; it
contributes no accepted state or failed exterior column. It cannot overwrite
the successful frame and boundary to which an earlier complement check belongs.

The adaptive candidate rule retains every boundary resolved by the adjacent
Ritz residuals, coefficient conversion estimate and energy-subtraction
roundoff allowance. Connected unresolved levels are resolution clusters, not
assertions of exact or physically meaningful degeneracy. Splitting/gap ratios
remain descriptions. Candidate use additionally requires a positive gap
relative to the residuals of the entire prefix and its first exterior state,
including conversion and subtraction roundoff. A resolved adjacent pair alone
does not qualify an internally inaccurate subspace. Varying the ratio cannot
select a unique manifold or
change this policy's stopping point. The legacy single-kernel policy and
complete-reference screening keep their original rules. Multiple nested
prefixes, a terminal prefix without an exterior level, and the unexamined
upper spectrum remain visible.

Extra independent starts begin at the observation floor. A small stable
prefix alone cannot stop exploration: a larger requested frame must include
the previous observation window, complete any cluster at its boundary, retain
the required exterior levels and reproduce the corresponding subspace across
starts. An independent Gaussian/Chebyshev probe then challenges the
complement of **all** checked returned vectors. It uses full physical vectors
and Hamiltonian actions, without selecting a physical sector or converging
individual exterior eigenpairs. An observed additional low direction prevents
candidate use and triggers growth. Inconclusive, failed or unaffordable checks
remain unresolved.

Plan for the evidence the request is meant to obtain. A fixed
`initial_count=max_count` request can qualify native convergence and supplied
pairs, but it provides no expansion comparison for this empirical route.
An adaptive-coverage study therefore reserves a genuine larger window and
its complete-path workspace, unless an applicable independent count supplies
the alternative below. At the allocation limit, an isolated lower prefix can
remain useful even when the highest returned cluster is open; its existing
prefix, exterior and complement requirements still apply. A fixed-window
convergence experiment is not automatically an adaptive-coverage experiment.

For an orthonormal retained frame `Q`, let `P = I - QQ*` and
`K = PHP + M QQ*`. The represented span is shifted to `M`; the other block is
the entire complementary compression. Choose an interval `[a, M]` with
`a` above the retained upper energy, using the retained energy span as
lookahead. The physical operator norm estimate sets the scale. Apply
`T_m((2K - (M+a)I)/(M-a))` to eight independent complex Gaussian columns.
These probes use `SeedSequence([seed, 0x435047, round_index])`, separate from
the eigensolver starts. The maximum degree is `2 * max_iterations` and checks
occur every 16 degrees, including the final allocated degree.

For a fixed unit eigenvector `u` and ideal independent `CN(0,I)` columns
`g_j`, `P(max_j |u* g_j| < alpha) = (1-exp(-alpha^2))^8`. Set this probability
to `delta = 1e-12 / max_count`. On the complementary event, the largest
computed polynomial-column norm divided by `alpha` bounds the magnitude of
the same polynomial at the least eigenvalue. Inverting the hyperbolic form of
`T_m` below `a` gives a lower estimate. The event concerns a fixed eigenvector
and holds across all degrees of this probe, so adaptive degree stopping needs
no extra union factor. New retained frames use fresh streams; there can be
at most `max_count` probes, giving an ideal-arithmetic union budget of
`1e-12`. A poor upper filter scale can make this check inefficient; it does
not turn its lower spectral estimate into an indexed Ritz residual bound.
The derivation is a complex-Gaussian specialization of the a posteriori norm
approach recorded in the [scientific references](../SCIENTIFIC_REFERENCES.md).

The implementation is floating point and uses a finite pseudorandom stream.
It **does not claim a certified actual missing-state probability**. Returned
frame orthogonality, coupling to its complement, coefficient conversion and
an explicit degree-dependent sensitivity allowance enter the comparison.
That allowance is `32 * epsilon * dimension * scale * (degree + 1)^2`, in
addition to twice the measured coupling, twice conversion error and the
checked boundary's residual. It is a conservative policy proxy, not a proved
forward-error enclosure for arbitrary matrix-free actions. Near that
uncertainty scale the result stays unresolved. Every checked degree retains
its polynomial norm, lower estimate, projected Rayleigh diagnostic and
orthogonality check. Rescaling the recurrence preserves its logarithmic norm;
nonfinite actions terminate without positive evidence.

Probe vectors are neither appended to the state archive nor reused as
accepted exterior states. Their costs and degree budget are separate from
native solver iterations. Metadata-only readers reproduce scalar decisions
and bindings without importing the numerical kernel or repeating the probe.
The complete derivation, adversarial cases and fixed-input costs belong to the
[method qualification report](../reports/adaptive-window-qualification-2026-09-10.md).

An independently counted finite interval, joined to a checked and stable
returned subspace, can instead close that interval without the empirical
challenge. This stronger but restricted branch preserves the observation floor
and required exterior levels: its count must reach the user's declared
`minimum_count`. A smaller exact interval remains useful evidence but cannot
stop the requested broader observation. Independent starts must still agree; a separate
expanded-block comparison is unnecessary for this already counted boundary.
The archive's `counted_interval_stop_rule` records this alternative explicitly,
without claiming that an unperformed expansion passed. It cannot override a
count conflict or an unresolved counted-subspace precision check. Old records
retain their original rule and are not upgraded on read.
Eligible empirical probes are restricted to the checked prefix or such a
counted interval. The search never elects a unique manifold dimension; physical
near-degeneracy and useful energy ranges still require the blind study's
physical scales, finite-size evidence and competing interpretations.

After an allocation or larger-frame failure has already stopped growth, an
otherwise stable prefix can receive its own complementary check. This is
available only after reaching the observation floor, with the original
independent-start, expanded-subspace and exterior-state checks for that
prefix. It cannot stop the search early. A positive result is
`partially_checked`, with `whole_observation_window_checked: false`, and
permits only the checked prefix and smaller independently eligible ones.
A previously observed missing low direction prevents this recovery. All
complement attempts retain their full evidence and separate costs. The recovery
preserves a useful low-energy subspace when a remote excited cluster exhausts
the allocation, without marking the entire observed window complete.
One probe's norm event also applies simultaneously to smaller energy
thresholds. If the largest eligible prefix is inconclusive, the policy can
reuse its retained observations at a smaller eligible boundary. This adds no
random draw or independent-start credit. The reader binds the reassessment
to that original probe; numerical-failure observations cannot qualify it.
Reassessment uses the entire already retained degree history. The gap estimate
uses the strongest lower estimate after its degree-dependent allowance, among
observations passing the orthogonality check; the last degree need not be the
strongest. Any valid observed low direction prevents a positive reassessment,
even when another degree appears positive. Original first-decision archives
remain readable at their retained weaker scope, provided their selected
prefix is bound to the original probe and hides no contrary observation.
This scalar reuse changes neither the native stopping rule nor the conditional,
uncertified meaning of the probe.
At the allocation limit, the policy first tries this reassessment on any
usable retained probe of the same unchanged frame, checking all original
prefix requirements again. If none succeeds, a new final check uses a separate
stream offset by `max_count + 1`, within the existing conservative union
allocation. Reuse can avoid that extra probe; a second seed could instead
support a wider boundary, so matched qualification must check every previously
supported prefix as well as cost.

### Independent finite interval counts

`count_max_sectors` defaults to 262144 in the shared policy; zero disables the
counter. The limit counts the reference configurations enumerated by a count
method. For a commuting Pauli reference of independent rank r it means all
`2^r` joint characters, not product-basis connected components, requested
eigenvectors or selected physical charge sectors. Eligible Majorana references
use gauge-sector enumeration instead. Changing this option in a new experiment
currently repeats the solve, so unnecessarily small allocations can cause
extra work before obtaining the same count evidence. For rational Pauli tensor Hamiltonians on a complete qubit space,
`pauli_count` chooses a deterministic commuting reference from physical terms.
It enumerates every reference character, including dependent-product signs
and physical multiplicities. The exact norm bound for the remaining terms
can separate reference bands and establish a finite count below a rational
energy threshold. Unsupported factors, an unaffordable complete enumeration,
or overlapping bounds leave the relevant count unavailable or inconclusive.
No target label, expected GSD or Ritz vector enters this exact calculation.

An applicable lowest counted interval can raise the adaptive observation
floor to its count plus exterior levels. The counter also checks returned
interval occupancy: a consistent omission across random starts cannot override
a contradicting independent count. Count conflicts prevent candidate use.
For a q-dimensional returned frame inside a counted q-state interval, residuals
and separation from the bounded exterior give a numerical subspace leakage
estimate. The exact count and this floating estimate are distinct evidence;
neither certifies every index in a larger returned window. The count is
independent of the eigensolver, while sharing the qualified exact physical
compiler. Its qualification includes separately constructed finite matrices
and the existing independent square-edge audit.

Archive, study, blind-history and size-series readers retain this per-prefix
evidence and the producer's count records. Reopening rechecks bound bytes and,
when requested, the returned pairs; it does not repeat the original searches,
start comparisons or exact character enumeration. Empirical observables keep
their explicit policy permission. These finite diagnostics do not determine
exact ground-state degeneracy, thermodynamic scaling or a topological phase.

## Explicit size selection and missing evidence

The size-comparison report retains oriented, uniformly scaled cell-shape
families separately from series with fixed transverse extents and contrasts
between different oriented shapes with equal cell count. It records
boundary conditions, shape parity, the requested and actually computed sizes,
and lengths of the declared cell-domain axes in the physical length unit.
Periodic-axis spans are generating-cycle lengths, not the shortest winding
cycle; open-axis spans are not finite-site diameters. Grouping does not assume
an axis-exchange or translation symmetry of the Hamiltonian, certify
commensurability, or establish statistical equivalence for disorder.

For every prefix selected at any measured size, the raw series also retains
that prefix at other measured sizes even when it fails the allocation rule.
Missing requested sizes and returned windows too short to reach it stay
explicit. Complete-spectrum error estimates and partial-frame residual margins
keep their separate meanings. This is geometric and finite-spectral assessment;
correlation-length separation, controlled extrapolation and a bulk-gap result
remain unperformed. In particular, fixed-width growth cannot alone supply an
all-direction thermodynamic limit.

The numerical agent selects which experiments answer a size question and passes
all of them to `compare_sizes`, including unavailable or uncomputed sizes.
A small implementation control does not automatically enter a scientific size
series. The selected list, original attempts and missing points remain bound.
A requested size or completed spectrum does not establish scaling adequacy.

An ordinary scan uses one `create_experiment` call with an `instances` list and shared
parameters, method and low-energy configuration. This expands to existing
independent experiments; it adds no execution recipe, batch state or research manager.
The solver policy applies across sizes, while its request counts and workspace
can adapt to each instance. A shared reason is optional. Subsequent experiments
remain available after any result. Physical metrics include the shortest
periodic cycle for one or two periodic axes, obtained by exact integer-winding
reduction and reported in double precision; this does not assess correlation
length or Hamiltonian symmetry.

An estimator failure preserves the eigensystem and other independent results.
A failed or unresolved solve does not prohibit another justified experiment.
Parameter scans and changed boundary conditions are separate experiment choices;
`compare_sizes` refuses mixing different definitions or parameters and groups
different boundaries into separate size series. A conditional fit selects one
boundary family. Explicit disorder may not define another geometry.
There is no automatic torus/sphere or higher-genus conversion. The
[gap and genus requirements](realization-protocol.md#low-energy-spectrum-geometry-and-scaling)
still govern interpretation.

Within each oriented uniform-growth or fixed-width sequence, `manifold_changes`
compares the internal splitting and exterior gap with their retained numerical
intervals. Missing or unsupported endpoints stay unavailable. These are finite
differences, not a plateau or thermodynamic diagnosis. Conditional interval
fitting can explicitly select `internal_splitting` instead of the default
`exterior_gap`; the declared scaling model must be justified for the selected
quantity. No common correction law or common q across boundaries is presumed.

Equal-cell-count families use every distinct shape pair in deterministic order
and label the result `shape_contrast`. In a common two-dimensional lattice this
compares cell-domain area at different shapes; it is not a size-growth sequence
or an extrapolation. Cell count alone does not match filling, boundary physics,
commensurability or Hamiltonian symmetries. The original sector selections,
oriented metric, unsupported prefixes and uncomputed shapes remain visible.
Compare such shape contrasts with local distinguishability and independently
assessed MES observations when available. A narrower band or more orthogonal
MES at the same area can coexist with stronger local distinguishability;
neither observation alone selects a topological interpretation. Reuse retained
spectra and measurements for this analysis; it requires no repeated eigensolve,
independent large-size reference or implicit fit.

For a GSD/gap question, compare competing q on the same justified size family
using both internal splitting and exterior gap, their uncertainties,
ordered-index coverage and state precision. `compare_sizes` already retains
these quantities together; two explicit `finite_size` assessments can examine
the two asymptotic questions without another classifier. Keep missing sizes,
sector omissions, parity, boundaries and aspect-ratio changes visible. An
isolated finite q-state band does not by itself establish exact finite
degeneracy, thermodynamic GSD or a topological phase. Local distinguishability,
symmetry-breaking alternatives and stability require additional evidence
appropriate to the question.

A supplied prediction retains the geometry, boundary, sector and asymptotic
assumptions that make it meaningful. It may enter initial research or a later
conditional question, with the original input exposure recorded. Later requests
may expand windows, change experiments or strengthen accuracy; they cannot
rewrite an earlier result or relax its original requirements to fit a target.
The shared input owner controls supplied information and inherited exposure.
The ED solver neither identifies nor hides a model; a Hamiltonian itself may
reveal its identity. Research without supplied target answers does not establish
complete model ignorance. Judge useful finite findings, unsupported claims and
follow-up choices separately from solver correctness or general TQFT recovery.

### Coverage-limited finite-size gap assessment

`low_energy_run assess` first reopens the original bound state archive and
then writes a separate numerical assessment. A returned exterior Ritz level
alone cannot justify a lower gap estimate: an unobserved excitation may lie
between it and the retained subspace. A successful complement challenge at a
smaller threshold likewise does not cover that entire apparent gap.

The assessment retains every returned prefix. It reports splitting and
adjacent Ritz-gap estimates separately from the coverage-limited gap
interval. For residual columns `R`, orthogonality defect `d < 1` and returned
energy span `s`, polar orthonormalization gives the collective correction
radius estimate

```text
root = sqrt(1 - d)
rho = 2 (||R||_F / root + s sqrt(1 + d) d / (root (1 + root)))
      + coefficient_conversion_estimate
```

The construction makes the complete returned frame invariant under a
Hermitian perturbation; it does not identify its ordered indices. Residuals
are combined across the frame, rather than using only the two adjacent
columns. A difference includes two such radii and a subtraction allowance.
For an empirically supported prefix, the lower gap is limited by the smaller
of the next returned energy and the independently checked complementary
lower estimate. Complete counted-subspace evidence can instead justify an
interior ordered gap or its explicitly counted exterior bound. Missing
coverage gives a zero lower estimate; missing spectral-prefix support or an absent
exterior level gives an unavailable gap. Conflicting evidence is rejected.
If a counted terminal subspace has an exterior lower bound but no returned
exterior level, the assessment retains that one-sided lower estimate and
leaves the two-sided interval unavailable.
The report separates `spectral_prefix_supported` from `subspace_supported`.
Counting and checking a complete band also supports its interior ordered
energies, but small internal gaps can amplify eigenvector rotations. Each
smaller state subspace needs its own count/leakage or empirical stability
and precision evidence. An interior positive gap therefore does not automatically qualify
those vectors for observables. Historical whole-window records without
per-prefix evidence retain unresolved prefix support when assessed today.
All intervals remain conditional numerical estimates, not certified floating
arithmetic enclosures or phase evidence.

Current adaptive results additionally require a residual/separation estimate
for **every** accepted state subspace. Repeating an identically biased frame
across starts or widths cannot establish its accuracy. For a prefix of width
`q`, conversion estimate `c`, complete-frame orthogonality defect `d < 1`, and
coverage-limited positive exterior separation `g`, the estimate is

```text
leakage <= sqrt(sum(i < q, (r_i + c sqrt(1+d))^2)) / (sqrt(1-d) g).
```

In the exterior eigenbasis the residual equation is
`(lambda_j - theta_i) <u_j,v_i> = <u_j,r_i>`; division by a lower separation
bounds each component. Replacing the returned vectors by an orthonormal basis
of their span adds the factor `1/sqrt(1-d)`. The complete-frame Frobenius defect
conservatively bounds every prefix's Gram defect. A frame with `d >= 1` cannot
pass pair checks, even if a caller supplies a loose tolerance. Counted-subspace
joins use this same normalization factor and their independent exterior bound.
The generic branch uses the covered gap estimate above, including collective
residual and roundoff allowances; it does not infer coverage from this residual
identity. Acceptance requires leakage no greater than `subspace_tolerance`.

The archive retains pre-precision `spectral_candidate` evidence separately from
the precision-qualified `empirical_candidate`, plus `quality.prefix_precision`
and the declared tolerance. An inaccurate smaller subspace can retain useful
ordered energies while a larger containing subspace remains usable. If no
candidate passes precision, the result stays unresolved. The metadata reader
recomputes these scalar decisions; historical records retain their original
policy without acquiring a new precision check on read.

An energy-checked window with no sufficiently accurate candidate uses any
remaining window allocation to seek a larger containing subspace. Returning
accurate ordered energies alone does not close the adaptive state search.
If growth is refused, its attempt remains explicit and a second finalization
preserves the pre-precision spectral claims.

The `reassess_supported_returned_boundaries` policy also checks whether an
already computed polynomial complement supports a larger returned prefix.
The full deflated frame, filter, random vectors and operator stay fixed. The
same Gaussian projection event bounds every degree and retained threshold;
only the boundary energy and its residual allowance change in the scalar
reassessment. No new draw, independent-start credit, eigenstate or stronger
floating-point certificate is inferred. Expansion/inclusion, fresh-start
subspace agreement and the declared exterior states must still support the
larger prefix. The original probe is retained and the archive reader replays
the threshold reassessment. Old assessments lacking the policy marker retain
their original coverage scope. This extends usable evidence without selecting
a manifold by a gap ratio or assuming a representation's expected degeneracy.

The shared `spectral_window.screen` and `finite_size.size_comparison` carry
these per-prefix records as `gap_assessment`. Returned adjacent Ritz gaps
remain separately named diagnostics. A supported terminal prefix is included
in the size series even when no exterior vector was returned and it was not
selected as a diagnostic candidate. Its one-sided gap evidence neither elects
a GSD nor authorizes local or entanglement probes. The numerical policy's
existing state and observation requirements still apply. Historical study
reports remain unchanged; this receiving view does not rewrite their analysis.

`spectral_window.interval_change` compares intervals only after the consumer
has justified matching physical definitions, units and geometry families.
Disjoint intervals can resolve a sampled increase or decrease. Overlap means
an unresolved change, never a plateau. Splitting and exterior gaps must be
compared separately; no ratio trend, two-size difference, narrow strip or
mixed-parity collection establishes a thermodynamic gap. The complete-spectrum
ED controls include hidden nearest excitations with `1/L` gaps behind an
apparently constant returned gap, overlapping errors, large scalar origins,
unresolved tiny energy scales and nested multiplets.

### Conditional extrapolation across comparable sizes

`finite_size.assess` consumes the existing per-prefix `gap_assessment` records
from a reopened size comparison. The caller declares one physically comparable
family, a positive length for every requested shape, and the scaling assumptions.
Same spatial dimension is checked; fixed couplings, boundary conditions, parity,
aspect ratio and the relevant correlation-length regime require scientific
justification outside the fitter. Missing spectra and unsupported or one-sided
gaps remain visible. The shared dense adapter uses the complete eigensystem's
ordered-energy error estimate, including coefficient conversion, plus a
subtraction-roundoff allowance. It supplies finite gap intervals for every
prefix with an exterior level. It does not qualify a prefix's state leakage:
`spectral_prefix_supported` and `subspace_supported` retain different meanings.
Historical reports without gap records keep that missing evidence; an archive
read never adapts or refits them in place.

The numerical agent selects this method with the optional `finite_size`
argument of `compare_sizes`. Coordinates must name the explicitly selected
experiments, including missing sizes. Assumptions are checked before an assessment
is saved; selecting experiments without assumptions does not trigger fitting. Each model
declares `id`, `powers`, `remainder_amplitude` and `remainder_power`; optional
`drop_smallest`, `minimum_points` and `max_vertices` use the method's documented
defaults. Exact rational scalars use `{"rational": [numerator, denominator]}`.
There is no target category, target count or automatically chosen scaling law.

For example, a separately justified constant-gap hypothesis can be supplied as:

```json
{
  "coordinates": [
    {"shape": [2, 1], "length": 2},
    {"shape": [3, 1], "length": 3},
    {"shape": [4, 1], "length": 4},
    {"shape": [5, 1], "length": 5},
    {"shape": [6, 1], "length": 6}
  ],
  "models": [{
    "id": "declared_constant", "powers": [],
    "remainder_amplitude": 0, "remainder_power": 1
  }]
}
```

This is a bounded product-spin integration example, not a proposed
two-dimensional scaling family or a default size recommendation. General
physical hypotheses require their own geometry and remainder justification.
An explicit `compare_sizes` call stores the raw series and conditional
assessment. Later inspection and freezing reuse that result without refitting.
Every selected model/range and prefix remains visible, including missing sizes
and allocation refusals. The assessment can be executed through the same tools
by a numerical agent or an ordinary research/test script; no new driver is required.

For every retained constant prefix dimension `q`, the method checks the declared
models and ranges against

```text
gap_q(L) = a0 + sum_p a_p / L**p + r(L)
a0 >= 0,  |r(L)| <= B / L**s
```

The implementation accepts at most two distinct positive inverse powers, with
an explicitly bounded faster-decaying remainder. It requires at least four
observations by default and more observations than fitted coefficients. Each
two-sided spectral interval gives two linear inequalities. Exact rational
elimination checks every potential vertex of the coefficient polytope and bounds
`a0`; it does not turn floating spectral estimates into certified enclosures.
The local full-rank argument uses `x=1/L`: for two positive powers `p<q`,
the derivative of a nonconstant `a0+a_p*x^p+a_q*x^q` has at most one positive
zero, so the combination has at most two distinct positive zeros. The cases
with fewer coefficients are immediate. Thus distinct positive lengths give
full column rank; finite observation intervals bound the coefficients.
A linear extremum on this bounded polytope can be restricted to an active face
until a vertex remains, including when some intervals reduce affine dimension.
Every vertex has a spanning set of active normals, which the complete
constraint-combination enumeration checks.

The default range checks use all declared sizes and then exclude the smallest.
Every requested model/range, incompatible fit and missing point remains in the
output. A shared explicit vertex allocation refuses a complete enumeration
before exceeding its budget; it never accepts a sampled subset. A positive
conditional assessment requires every requested fit to be compatible and every
requested range to be complete. Its envelope includes all compatible fits;
failed requested fits still force the aggregate to remain unresolved. Allowing
zero is a compatibility result, not a proof of gaplessness.

The assumptions apply beyond the measured sizes; finite data cannot establish
them. A finite plateau can have either a positive or a closing unobserved tail.
Accordingly `bulk_gap` and `selected_q` remain null even when every conditional
check is positive. The method neither chooses a physical GSD nor automatically
tracks a manifold whose dimension changes with size. Exponential/logarithmic
corrections, critical exponents and crossovers need separately justified models.
This restriction belongs to this particular conditional fitter. It does not
require every scientific size comparison to supply a rigorous remainder bound;
other empirical analyses retain their own assumptions and uncertainty under the
[finite-size design](#finite-size-analysis-of-topological-data).
The shared handoff remains a full-chain integration boundary; this numerical method
produces a separate assessment and never rewrites a completed study.

### Generated qualification and numerical-agent improvement

The claim-scoped `ed_qualification` driver supplies a repeatable development
cycle through the existing numerical execution boundary. Its finite campaigns
declare every structural family, seed, dimension, precision allocation and
fault injection before running. Ordinary cases expose no reference states,
counts or gaps to the solver. Synthetic real/complex full spectra exercise
the actual iterative kernels; independently assembled local controls also
exercise the physical compiler. Complete diagonalization supplies the
assessment oracle, whose residual accuracy is retained and checked separately.

The initial generators cover degeneracy beyond the state allocation, nested
bands, misleading first gaps, closing gaps, crowded exterior levels, irregular
gap ladders, energy scales/origins, random local fields, disordered Ising,
Heisenberg and random multibody Pauli operators. Deliberately faulty native
solvers omit a lowest direction or return the same rotated boundary across
starts. These named negative controls alone use oracle-derived vectors to
construct incorrect native outputs. They never supply positive reference
information to ordinary runs.

Additional local controls exercise spin-1 exchange and anisotropy, chiral
three-state clocks, mixed two/three-state factors, complex fermion hopping,
pairing with density interactions, and interleaved fermion/qutrit factors.
Their explicit `sites` coordinate declares complete dimensions from 64 through
2048; it is a diagnostic allocation, not a solver or lattice-contract limit.
The reference applies spin ladder, clock and occupation rules directly to
every basis state, including both fermion parities and reversed reference
orders. It does not call the lattice interpreter or matrix-free compiler.
Exact local algebra, adjoint and grading checks qualify these representations;
deliberately removed Fock signs and changed spin matrices must fail the
independent full-action comparison. These random finite problems are not a
matched physical finite-size series.

Every accepted energy, splitting, gap interval and subspace is compared with
the complete oracle. Required useful-recovery cases prevent blanket
`unresolved` from qualifying as an improvement. When the complete floating
oracle itself cannot meet the requested pair tolerance, that positive recovery
expectation is unavailable; false-acceptance checks still apply. An explicitly
declared arithmetic-resolution allocation is a separate control, not a silent
tolerance change or repair of the original run.

One failing case does not erase the remaining denominator. Each campaign
retains its experiment, all case outcomes, costs and a final complete report; failures
also retain the full matrix and oracle states. Solver or assessor exceptions
retain their input and accuracy requirements. A failed campaign exits with a
nonzero status, preventing dependent validation stages from claiming completion.
Old failures and completed campaigns remain immutable.

The numerical-method development session uses these campaigns to qualify
changes to solver calling or spectral-assessment policies. Select the workload
for the affected mathematical claim and retain relevant counterexamples. This
development task is separate from a numerical research agent choosing
experiments, interpreting evidence or revising a physical hypothesis. For an
affected method policy, the qualification cycle is:

1. Declare a broad exploration cohort and add retained failures as regressions.
2. Diagnose the mathematical or implementation defect without weakening the
   original input, accuracy requirement or negative control.
3. Compare the same cases under the candidate policy. The comparison rejects
   changed fault controls, inputs, allocations or recovery requirements,
   continuing failures, and loss of any previously correct usable subspace,
   including one outside the initial minimum required-count list. Known wrong
   baseline cuts are excluded. It records each lost count and reports
   elapsed-cost ratios separately from correctness.
4. Run a complete, previously unused seed cohort and the relevant retained
   physical cases, then check affected consumers and archives before adoption.
   A validation counterexample used to guide another fix becomes exploration
   evidence; the revised policy needs fresh validation seeds.
5. Extend dimensions, structures and operator domains from remaining gaps.

This is an executable qualification/feedback mechanism, not an automatic
code-promotion service. Finite campaign success establishes no universal or
implementation-wide missed-state probability. The retained F 3×3 Hamiltonian
is one physical convergence/coverage/cost regression; it is neither the whole
qualification denominator nor a comparable finite-size scaling series.

Research-agent improvement instead concerns the quality of physical judgments
and subsequent research choices. Evaluate actual studies and their use of
reviewed experience on additional problems, keeping target answers and
independent references on the evaluator side. Useful measurement selection,
correctly scoped conclusions, revised explanations and full added cost matter;
more tool calls, accumulated instructions or changes to a solver do not by
themselves establish research improvement.

The matched-size `ed_size_qualification` campaign holds couplings and physical
boundary conventions fixed across 6--10 sites. Its six spin/fermion families
include a closing band, a massive band, edge modes, exact degeneracy,
size-dependent frustration and tunneling splittings. It checks ordinary ED and
explicit omitted-lowest/biased-frame controls against complete independent
occupation-action spectra. Uniform open fermion chains additionally have a
separate analytic full-Fock gap law, qualifying the declared model/remainder and
range checks. All candidate dimensions remain retained; an oracle test band
never enters the ordinary solver's allocation or subspace choice.

### Numerical test selection and autonomous acceptance

Test scope follows the claim being checked, not runtime, matrix size, use of a
real LLM, or the number of tools exercised. A guided study can run real ED/DMRG
and traverse every interface while leaving research planning untested. A
complete autonomous study can use a modest physical instance if the agent
reaches a justified endpoint without a prescribed research route.
The [development retrospective](../reports/numerical-test-strategy-retrospective-2026-09-26.md)
records why both boundaries matter: directed successes were overextended into
autonomy claims, then unfinished E2E became an unnecessary development dependency.

Keep three obligations distinct: matched small-ED controls qualify an affected
DMRG implementation; an explicitly method-directed question can test actual
small-ED/finite-DMRG preparation and measurement; a general research question
leaves the initial and subsequent methods open. A directed test withholds target
phases, ranks, matrices and successful parameter schedules, but still does not
qualify autonomous method selection. General method-choice acceptance assesses
useful actual calculations and justified alternatives or stopping, not DMRG call
counts. Record the question and role/help source actually received; continuations
and historical ED-first inquiries retain their original qualification scope.

| Changed claim or behavior | Required evidence | What it does not establish |
| --- | --- | --- |
| A solver call, Hamiltonian action, measurement formula, error estimate or retained-result reader | Focused positive/adverse controls against full small ED, a qualified independent reference or an already qualified composition; exercise the affected public consumers. | Correct tool output does not show that an agent selects it or interprets it well. |
| Execution, retained-state reuse, reconnection or handoff across owners | Focused integration through the actual affected execution and consumer path, including the relevant failure/recovery case. Use native calculations where mocks cannot check the claim. | A scripted complete path or reopening old output is not a new autonomous study. |
| A selected scientific judgment: precision, applicability, evidence interpretation, refinement or stopping at a supplied decision point | A focused actual-agent task with relevant retained or newly computed evidence, positive/adverse cases as appropriate, and independent assessment. Leave the decision being tested open. | Supplying the question or starting evidence does not test whether the agent would discover that question, select that evidence or manage the complete study. |
| Whole-study planning, discovery and prioritization of questions, coordinated tool use, research-level continuation and stopping | An ordinary general-task episode giving the changed behavior a meaningful opportunity, through actual execution and a scientifically assessed usable endpoint. Reuse applicable focused controls. | A prescribed route, developer-selected endpoint, incomplete invocation or scripted full path cannot qualify autonomous completion. |

For each development unit, state in the existing work record what could change
for a scientific consumer, which tests exercise it, and which earlier evidence
remains applicable. Local implementation changes with preserved scientific and
agent-visible behavior normally need the first two rows only. Documentation,
formatting and equivalent refactoring do not require a new LLM study merely
because they changed a commit. Agent-consumed instructions are behavioral
inputs even when stored as Markdown. A changed numerical result or error/status
meaning needs actual-agent follow-through when it can materially change research
choices not covered by the existing qualification. First isolate the affected
decision where possible. If the claim concerns discovering that decision or its
interaction with the rest of the research loop, retain whole-study acceptance
as a separate obligation. Uncertainty does not automatically make a complete
E2E the prerequisite for fixing or testing the local behavior.

Start complete autonomous qualification as soon as the intended research path
is usable; do not defer its first run until all components appear finished.
Repeat relevant complete studies when consequential changes to general
instructions, model/settings, tool access, evidence exposure or stopping alter
the research loop beyond the scope of existing evidence; when focused controls
cannot explain an observed study-level failure; or when the claimed autonomous
capability expands. A local interpretation correction normally gets its focused
decision test first; a complete episode is needed for its broader research claim,
not automatically for every changed interpretation or tool.
Changes within one delivery may share this qualification. At release, review
complete-study evidence against the delivered behavior: rerun affected paths,
and reuse unaffected evidence with the intervening changes accounted for.
A release-node review is required; a fresh expensive campaign for every commit,
model or previously uncomputed size is not.

The current first-release acceptance is a specifically requested exception to
reusing earlier whole-study episodes. The
[roadmap acceptance boundary](../ROADMAP.md#first-release-benchmark-and-publication-boundary)
owns the current testset-1/2 inputs, required identification and observables,
deferred capabilities and separate historical-proposal obligation. Run that
release scope from H on one clean common candidate revision, with the same
general role and no prior states, researcher history or evaluator answers.
Older studies and focused controls remain method/evaluator evidence; they do
not substitute for those fresh complete episodes. Record every required case's
actual scope, omissions and independent assessment. Missing identification or
extraction required by that release criterion fails the relevant acceptance
claim even when the report honestly calls it unresolved. Do not
splice trajectories from different scientific implementations to claim this
common-head qualification. This campaign does not introduce a permanent
per-commit E2E rule; see the release acceptance owner in the roadmap.

Keep per-quantity development active while a complete study runs. TEE region
contractions/subtractions, MES optimization and candidate-span sensitivity,
complex S conventions, relative-phase precision and derived dimensions each
need their own focused scientific controls. A callable method or successful
handoff does not close its accuracy or efficiency questions. Conversely, an
unfinished E2E does not prevent improving a method on fixed retained inputs.
Use the [quantity-level development sequence](../ROADMAP.md#quantity-level-focused-development-and-goal-correction)
to identify the remaining concrete questions. A focused test may perform real
ED/DMRG and take substantial time; it is classified by the question and
controlled variables, not by runtime. Keep production research instructions
general and the running source unchanged.

In the existing work record, name the next independent focused question and
the particular E2E result still awaited. Record a concrete dependency if the
focused work really needs that result; unfinished release acceptance alone is
not one. Resource contention may delay another heavy calculation, while source
review, small controls and retained-evidence analysis continue. Review E2E
findings as they arrive and turn reproducible defects into focused regressions
immediately. Do not wait for the final analysis to start their repair. Track
calculation, resource waiting, provider interruption and repetitive review
separately; none alone measures development throughput. No fixed test-time
ratio, automatic walltime termination or additional scheduler follows.

The numerical E2E boundary is physical task input, autonomous study through real
execution, and a scientifically assessed, reopenable result usable by the
downstream consumer. A full-chain E2E also exercises target-aware comparison and
the lattice proposer's consequential response through their ordinary exposure
boundaries. A numerical episode does not qualify those other roles by itself;
a scripted full-chain integration does not qualify numerical autonomy. Changes
to that handoff require the affected actual consumer, not a new category search
or repeated numerical solves solely to regenerate unchanged evidence.

Autonomous research qualification uses the same general numerical-role task
across benchmark models. Supply the physical definition and filling/sector
conditions, allowed resources, and eligible original evidence or reviewed
general method knowledge. Do not supply a developer-selected next calculation,
candidate count, refinement schedule, reference size, measurement sequence,
desired result or case-specific stopping rule. The role owns those decisions.
Selected follow-up questions remain valid scientific tasks, but their executions
qualify the supplied question rather than independent end-to-end planning.
Instruction breadth and evidence scope are separate: deterministic tests can
prescribe parameters, and a judgment test can ask whether supplied observations
are adequate. If it also supplies the required answer, next refinement or
stopping decision, it tests execution of that recipe instead. Use relevant
contrasting evidence to test judgment, without leaking benchmark answers or
turning evaluator preferences into mandatory scientific conclusions. Explicit
precision requirements are valid task inputs but cannot demonstrate autonomous
selection of the same requirements.

Evaluate the complete episode outside the research context against reviewed
Hu/Xiao and independent references, including useful positive extraction,
convergence decisions, missed feasible observations, and warranted uncertainty.
Keep numerical precision distinct from finite-size differences and compare
like-for-like physical and matrix conventions. A collection of guided controls,
or repeated correct abstention, does not establish autonomous extraction.
Developer scientific steering during a run makes that episode assisted; retain
it as such rather than counting the continuation as an unassisted success.
An operational allowance ending a run is a limitation of that test, not proof
that the scientific question was adequately investigated. These distinctions
use existing inputs, transcripts and reports; they add no runtime gate or role.

Before an autonomous run, record its evaluation question, allowed scientific
inputs/history, relevant benchmark scope and criteria for useful, accurate
evidence on the evaluator side. Explicit task-specific precision requirements
belong in the task; otherwise assess the agent's justified precision choices,
without imposing a stronger undisclosed target after seeing its results. Keep
finite-size differences distinct from numerical error. The ordinary general
task and tools remain available; do not make a passing route by giving the role
the expected answer or next action.
Evaluate the whole trajectory, including whether it:

- obtains independently checked useful evidence, with the required numerical
  precision and appropriate physical conventions;
- uses convergence, coverage and measured-quantity stability to decide which
  refinement, competing explanation or size/geometry comparison is needed;
- separates numerical refinement from physical finite-size dependence for
  gap and applicable topological data, choosing a justified comparison or
  extrapolation and retaining uncertainty when the sizes cannot support it;
- manages actual jobs, retained states, interruptions and collection correctly;
- pursues feasible, consequential follow-up rather than repeatedly abstaining,
  repeating the same diagnostic or expanding size without a scientific reason;
- recognizes when observable precision already supports the scoped physical
  decision, when more accurate states remain necessary, and when a geometry or
  applicability limitation cannot be repaired by more digits at the same size;
- ends with supported conclusions and explicit remaining uncertainty, leaving
  evidence usable by the ordinary public readers and affected consumers.

Complete does not mean a phase verdict or every observable for every model.
Failed prerequisites can justify stopping before expensive topological
extraction. Conversely, an honest inconclusive report is not automatically a
successful autonomy test if the agent missed a feasible discriminating step.
The release evidence must include useful applicable extraction as well as
adverse judgment; one successful episode supplies no all-model reliability
claim. Select representative problems by the physical and decision differences
being claimed, using reviewed Hu/Xiao cases and independent controls. Do not
require the Cartesian product of every model, local space, method and size.

Keep failures in the denominator and retain operator intervention explicitly.
An interrupted role resumed with unchanged scientific context is the same
episode, not an independent success. A failed example used to design a fix
becomes a regression; a subsequent transfer or reliability claim also needs
fresh problems or independent episodes that were not used to tune the fix.
Repeated successful reruns of one exposed route cannot supply that evidence.

Review total experiment cost separately from correctness: numerical computation,
agent decisions and orchestration overhead. Reduce redundant polling, duplicate
work and unnecessary copies, and choose informative representative inputs.
On one host, stage whole-study benchmark invocations according to the actual
compute capacity and expected jobs. A shared C pool preventing over-allocation
does not make simultaneous launch of every research role useful. The ordinary
full-chain cohort already runs sequentially; local qualification can use the
same sequencing without adding a cross-study scheduler. Independent jobs inside
one research episode can still overlap. Retain operationally interrupted
episodes as continuations of their original science, with explicit intervention
and no added scientific steering. Historical prepared records without a live
retry owner are not an active execution queue.
Memory estimates coordinate concurrent execution; temporary occupation causes
waiting, not a negative scientific result. Walltime prompts review, not an
automatic kill or successful stopping decision. If an explicit operational
allowance ends the test, retain partial evidence and leave the unexercised
autonomous scope open rather than shortening or steering the study to pass.

### Local algebra and representation choice

The finite numerical input is an ordered tensor product of explicitly defined
local spaces of dimensions d_i. The seven standard benchmark families do not
bound those dimensions or exhaust the physical operator choices. The existing
`LocalSpace` boundary accepts supplied finite bases, matrices and grading.
Equal local dimensions do not identify two physical operator representations.

The finite basis is ordered and orthonormal, with dimension given by its
number of labels. A local operator is specified by its matrix in this basis;
equivalently, O = sum_ab O_ab |a><b|. Existing sum, product and adjoint
expressions compose these operators. Grading is supplied explicitly when
needed. Labels identify basis elements without selecting a physical model.
An authoring helper can emit this same definition, but must not infer
interactions, global constraints or many-body sectors from the labels. Any
additional degrees of freedom belong in the explicit physical input. Keep
construction recipes out of numerical capability descriptions.

Spin s is a known finite representation with d=2s+1 and basis ordered by
descending m. Its matrices follow Sz|m>=m|m> and
S+|m>=sqrt(s(s+1)-m(m+1))|m+1>, with S- the adjoint and hbar=1.
Parameterizing this standard formula is distinct from searching for a
representation of unknown relations. Qualification must check the commutators,
adjoints, Casimir identity and independent higher-spin numerical controls. General
finite-dimension and mixed-space tests remain necessary for operators outside
this spin family.

A future representation constructor can produce the existing `local_spaces`
boundary from generators, relations and an explicitly selected representation.
Relations alone generally do not determine the Hilbert space: spin commutators
still require a spin/Casimir choice, and direct sums can change multiplicities
while preserving the same relations. The request also needs the star/adjoint
structure, positive Hilbert inner product, grading, central-character or sector
choices where relevant, and the finite/infinite representation domain.

The output should include the declared basis, dimension, matrices or occupation
actions, parity and complete checks of the asserted relations and adjoints.
Representations not known to be complete remain candidates. Local
representation choices must not silently select a global many-body sector.
The current numerical consumer continues to accept explicit physical data;
these checks do not authorize the ED solver to infer or replace that data.

An infinite-dimensional algebra needs a separate approximation declaration
before finite ED. For example, finite matrices cannot satisfy `[a,a†]=I`
exactly, since taking traces gives zero on the left and a positive dimension
on the right. An explicit finite projection must retain its relation defect
and cutoff-convergence obligation. The current local controls establish
concrete representations and test this consumer boundary; a general
relation-to-representation search tool remains deferred until concrete reuse
justifies its scope and the public upstream interface is agreed.

## Scientific size requirements and the current consumer gap

For the existing two-qubit-cell example, 2-by-2 and 2-by-3 contain only 8 and
12 qubits. These are useful implementation controls and finite diagnostics;
they do not provide strong two-dimensional gap/GSD scaling evidence. Adding
more tiny clusters or merely extending one fixed width does not establish
access to the two-dimensional large-size regime.

Size planning must start from the scientific question: both physical lengths,
the shortest noncontractible cycles, aspect/commensurability families,
correlation or crossover scales, and the effects of removing small-size data.
Track candidate q without selecting the target's rank. Compare internal
splitting, exterior gap and their ratio under adequate spectral/sector coverage,
then examine finite-size correction models and alternatives. A particular
number of sites or a positive fitted intercept is not a universal adequacy
criterion. Neither is the flexible development-test dimension reference a
production bound.

Hu's pinned design already separates smoke and spectrum size sets in
[`multi_size_spectrum_campaign`](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/library/ed/stages/multi_size_spectrum_campaign.md)
and uses physical-cycle/shape information and consumer costs in
[`feasibility_estimation`](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/library/ed/stages/feasibility_estimation.md).
The present size-role amendment follows that distinction. The inspected
[`registry`](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/library/ed/implementations/registry.toml)
marks feasibility experimental and the general matrix-free action,
sectorwise Lanczos and multi-size campaign as specification-only. That pinned
registry is a historical capability review. The later D consumer is now
connected here, with its own qualification and explicit coverage limitations;
the pinned registry itself supplies no qualification for that implementation.

> [!NOTE]
> The source repository `liangdonghu/autoTQFT` requires access from its owner.

The dense reference's complete-basis requirement is its own qualification
scope. Scientific gap studies need a qualified low-energy solver, appropriate
matrix-free/sparse representations, verified symmetries when used, and covered
low-energy windows across all relevant sectors. They do not inherently require
every excited eigenvector. Residual convergence alone does not establish that
all lowest states or sectors have been found; any adaptive state-count expansion
must retain coverage and next-state/isolation checks independently of any
supplied target q. A conditional q test still needs exterior levels and retains
unfavorable or competing candidates.

Memory estimates describe the complete chosen finite calculation, including
selected measurements and postprocessing, so concurrent tasks do not contend
for the same memory and CPU. Use the maximum simultaneously resident memory
across assembly, solving, measurement and analysis, with reasonable spare
capacity. Retained states and other live data count in the stages where they
remain resident; released workspaces do not. Do not add sequential stage peaks.
Avoid underestimation; accurately matching peak RSS is useful but not required.
Representative checks
find omitted allocations and need not precede every new size. These estimates
are not budgets, cost-saving targets, scientific selection rules or execution
limits. Actual physical capacity and explicit user restrictions remain separate.
Estimate time separately.
Maximize useful spectral
size coverage independently of the more demanding EE/ES or modular state set.
The present dimension/run/measurement allocations are execution controls, not
an implemented automatic scientific cost planner. If scientific sizes are
unavailable, return the incomplete request and missing consumer/resource
capability. Enlarging the dense reference's dimension limit or treating
small-instance comparisons as scaling does not close this capability gap.

### Memory and low-energy state coverage

The shared [local resource policy](numerical-input.md#local-resource-planning)
owns host observations, user allocations, concurrent work and measured-cost
adaptation. Those are numerical/runtime responsibilities; the formulas below
describe ED costs within that policy.

Development scenarios below illustrate resource estimation;
they are not default requirements or production limits. Record actual execution
capacity in bytes, distinguish it from total host RAM, and account for
simultaneous workers and runtime headroom. These formulas inform numerical
estimates, not a separate resource planner.

The numerical estimator's goal is an explainable, reasonably conservative
estimate for concurrent execution, not a tight or certified bound. Count the main allocations that
coexist in each stage, include solver/backend workspace and necessary copies,
and add explicit runtime headroom. Increasing the retained/working-state
count or a future DMRG bond dimension requires updating that estimate before
growth. Fixed-workspace iterations taking longer do not by themselves justify
continually increasing memory use. C consumes the estimate to arrange concurrent
jobs; it does not infer numerical workspace requirements or decide scientific
scope. Significant underestimates require correcting the estimator,
configuration or implementation. An estimate being exceeded is not a reason to
terminate the calculation. Do not turn estimate accuracy into an additional
scientific or per-size execution gate.

For an explicit complex128 CSR/CSC matrix with working dimension D, index
width b_i bytes and nnz stored entries,

```math
M_H \simeq (16+b_i)\,\mathrm{nnz}+b_i(D+1),\qquad
M_{\rm solve}\simeq 2M_H+16D N_{\rm live}+M_{\rm basis}+M_{\rm other}.
```

Two sparse matrices are a conservative allowance for a retained matrix and a
copy; they are not a guaranteed bound on construction or solver temporaries.
N_live counts simultaneously retained Krylov, locked/returned and working
vectors without assuming a three-vector recurrence describes the whole solver.
Use the actual scalar/index types. Account separately for basis maps, triplet
assembly, restart/orthogonalization workspace and serialization. Compare the
peaks of construction, solving and state reconstruction/measurement, retaining
the persistent allocations in each phase. Shift-invert factorization requires
its own fill-in estimate; two H arrays do not bound it. Matrix-free action can
avoid explicit H storage, but its caches and action time still need estimates.
The [SciPy eigsh documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.eigsh.html)
specifies the Krylov-vector control, linear-operator interface and additional
linear solves required by shift-invert.

For two qubits per cell without symmetry reduction, one complex128 vector is
4 MiB at 3-by-3 (D=262144), 256 MiB at 3-by-4 (D=16777216), and 64 GiB at
4-by-4 (D=4294967296). Sixty-four live vectors at 3-by-4 alone occupy 16 GiB.
These are storage arithmetic examples, not recommended solver settings,
admitted runs or a claim that these shapes suffice for scaling. The existing
dense reference would require a 1 TiB H at 3-by-3 before its full eigenvectors
and diagnostics. Its limits cannot be used to infer sparse ED feasibility.

The required result is a covered low-energy window, including candidate
manifolds and exterior excited levels. Expand the requested window when a
candidate reaches its edge; do not set its size from a target degeneracy.
An exactly degenerate eigenspace is a further coverage concern: a single
starting vector cannot generate its full multiplicity in exact arithmetic.
Qualify block or independent-start/deflation methods, orthogonality and sector
coverage against complete small controls, and retain uncertainty when coverage
is unresolved. [KrylovKit's repeated-eigenvalue discussion](https://jutho.github.io/KrylovKit.jl/stable/man/eig/)
explains both this limitation and the starting-block multiplicity limit.

Ground-manifold vectors suffice for many static local and entanglement
measurements, once that manifold is established. Gap studies also need exterior
levels; adiabatic modular protocols need qualified states/gaps along the path.
Dynamical responses can instead require action on an excited state such as
O|psi>, spectral-window information or time evolution. Finite-temperature
studies need additional thermal information. None of these requirements implies
that every study must compute and retain the entire eigensystem.

The [current hu implementation audit](../reports/numerical-size-role-correction-2026-09-08.md#current-hu-source-review)
records the executable estimator, solver specifications and actual integration
worker separately. Reuse those boundaries when qualifying a low-energy consumer;
do not silently replace the complete-spectrum reference's quality contract.

## Spectrum and candidate allocation

The common `low_energy.solve_iterative` uses the same adaptive native solver
with tensor or standard SciPy CSR action. `matrix_free.ProductOperator` owns
exact local/JW compilation and generic numeric sparse assembly; conserved
sectors reuse that assembler after their exact invariance check. Observables
compile whole operator words before any final restriction. There is no second
sparse eigensolver or model-identity dispatch in this path.
Exact-definition validity and numerical matrix acceptance are separate checks.
Dense and CSR matrices record the Frobenius norms of `H-H†` and `H-H.real`
before a Hermitian driver or assembly correction. The construction check uses
`max(abs(H-H†)) <= 1e-10` in the supplied energy units, independently of solver,
gap, optimizer and physical-comparison goals. Exact non-Hermitian definitions
remain rejected. The entry criterion does not grow with matrix dimension or an
unrelated real background; measured Frobenius corrections still enter operator
error accounting. Estimated conversion/assembly allowances remain diagnostics.
Already-real double arrays need no imaginary scan. When the exact definition does not establish a physical imaginary action,
complex explicit matrices may use real double when `max(abs(H.imag)) <= 1e-12`; the discarded Frobenius
norm is included in operator error, and tighter requested state/energy accuracy
must still be met. The realness scale is a conservative construction default,
not a physical gap threshold. Complex momentum bases are checked in their
actual represented coordinates. No sparse matrix is densified for these checks.
After raw checks, Hamiltonians round conjugate entries together so either
triangle defines the same matrix. The raw norms, correction norm and
workspace are retained, and correction errors enter the existing requested
energy/subspace accuracy checks. Matrix-free actions retain their exact local
definition checks and double conversion diagnostics without forcing assembly.
General observable words receive no Hermitian projection.

Public `create_experiment.method` accepts `auto`, `dense`, `sparse` and `matrix_free`.
After the declared complete-pilot decision, `auto` prefers CSR only when its
COO assembly upper estimate and complete adaptive workspace through the requested ceiling
fit the allocation. It separately accounts for a retained original H and the
actual exact centered tensor sum, whose assembly temporaries may differ.
Otherwise the same native algorithm uses tensor action. Every grown window,
standard recovery and complementary probe still checks its full resident workspace.

Sparse transition storage uses each local tensor product's total nonzero
count, summed before cancellations. For a restricted block it also uses the
selected-row fanout bound, taking the smaller valid upper bound. Full-row
scratch, COO/CSR copies and raw Hermiticity work remain separately reserved;
zero rows in local raising/lowering/projector matrices need not be charged as
nonzero stored transitions. This requires no global matrix or sampled sparsity.

The same ceiling estimate now applies to explicit matrix-free and conserved
sector requests. It includes earlier native allocation shapes, the current
recovery allowance, retained frames and the separate complementary-probe phase.
Reference storage uses the existing exact reference experiment without building its
eigenbases during planning; count setup retains its bounded label/object proxy.
Sequential workspace peaks are maximized while persistent/allocator storage
is retained. The history follows the configured doubling ladder when the
exterior window fits the first block and no optional count changes its start;
other requests retain an envelope over possible growing widths. Fixed-window
requests charge no preceding frame. COO construction and subsequent raw
Hermiticity checks have separate live peaks, with the larger assembly workspace
retained as an allocator allowance during solving. Native retention reserves
half an additional estimated solver workspace for proved-real float64 actions
and two for complex128 actions, as qualified by matched allocation controls and
retained larger requests. These allowances remain conservative planning terms,
not portable RSS guarantees or coefficients fitted to each incoming size.
The [memory-planning qualification](../reports/numerical-memory-planning-2026-09-14.md)
records their evidence and remaining slack. This includes the configured ceiling even when the initial block
fits by itself. It does not reserve an unspecified, unlimited future window.
An agent may choose a feasible follow-up allocation when further states are
needed; a retained partial result does not acquire the larger scope implicitly.
These estimates experiment representations and requests; they do not terminate a
running job from measured walltime or RSS. The source-bound request and archive
retain the selected representation and assembly/solve costs. Historical
`matrix_free_low_energy` request records remain readable; new requests use
`iterative_low_energy`.

For a complete spectrum, retain every q from 1 through the full finite
dimension. Partial frames instead use every retained prefix with the separate
index/count/error qualifications described above. The splitting and exterior
gap are

```math
\delta_q=E_q-E_1,\qquad \Delta_q=E_{q+1}-E_q.
```

The terminal q has no exterior level. With the consumer's ordered-energy
error estimate r, allocation requires $`\Delta_q-2r>0`$. A resolved q=1 is
retained as a single-state reference. For q>1, also require

```math
\frac{\delta_q+2r}{\Delta_q-2r}\leq\eta,\qquad \eta=0.1.
```

The initial ratio reuses the earlier
[`reference_study` policy](../../prototype/autotqft/realization/reference_study.py).
It assigns computational effort, not degeneracy, topological order or database
admission. The low-energy policy declares it as `ratio_limit`; measurements
select explicit prefixes independently of this diagnostic allocation. Every prefix
remains available even when it receives no local/entropy probes; competing q
values are preserved. Floating-point margins are diagnostics, not interval
certificates. The count of levels within 2r of E1 is separately labelled a
diagnostic-resolution cluster; `ground_state_degeneracy` remains null.

Size comparison reports raw splitting, gap, error-adjusted ratio and allocation
for each common q in the explicit spectrum size set. It consumes each run's
retained prefix assessment, including its original tolerance, precision evidence,
coverage and nonresults; it does not rescreen the summary with new defaults.
It records `size_coverage`
as `not_requested`, `incomplete` or `declared_sizes_completed`. The agent selects
the scientific series; unrelated smoke experiments remain in the research ledger.
Even a completed set of tiny, explicitly labelled spectrum
sizes supplies no scaling certificate. `bulk_gap` and `topological_GSD` remain null. Fitting
windows, correction models, geometry classes, sector completeness and stability
tests require a separately qualified analysis method.

## Local, ordered-product and entanglement measurements

The public `measure(kind="local_regions")` additionally accepts explicit
bounded `regions`. All transition density matrices
$`\rho_{mn}=\mathrm{Tr}_{\bar A}|n\rangle\langle m|`$ enter the map
$`D(O)=V^\dagger O V-\mathrm{tr}(V^\dagger O V)I/q`$; comparing only
individual-state diagonal density matrices would miss coherent transitions.
Restrict the local algebra to parity-even Hermitian matrices. The leading
singular value $s$ of this Hilbert-Schmidt map gives the floating upper
estimate $`\|D(O)\|_{op}\leq\sqrt{d_A}s`$ for $`\|O\|_{op}\leq1`$, since
$`\|O\|_F\leq\sqrt{d_A}\|O\|_{op}`$ and $`\|D(O)\|_{op}\leq\|D(O)\|_F`$.
A normalized Hermitian witness supplies a measured lower value. The induced
norm is invariant under a unitary change of the supplied frame. Full and
compressed states share the graded region convention. These finite-frame
diagnostics carry the original spectral evidence and do not establish its
accuracy, other-support indistinguishability, thermodynamic order or a phase.

For each selected physical factor, use diagonal matrix units and the real and imaginary
Hermitian combinations of off-diagonal units of equal local parity. These
operators have norm one and span the parity-even onsite Hermitian algebra.
For ordinary bosons/qudits this is the whole onsite Hermitian algebra; for
fermions it deliberately excludes parity-odd onsite operators.

For each allocated subspace with orthonormal columns V and projector P, retain
the entire $`V^\dagger O_i V`$, including off-diagonal entries, and

```math
\left\|V^\dagger O_iV-\frac{\operatorname{Tr}(V^\dagger O_iV)}q I_q\right\|_2.
```

The scalar deviation is invariant under a change of basis within this fixed
subspace. Comparing only diagonal expectations would miss the local
distinguishability of symmetry-breaking states expressed in a cat-state basis.
For q=1 this test is vacuous and is labelled accordingly. Vanishing onsite
deviations do not establish indistinguishability for all bounded regions.

For each selected pair of distinct factors and every pair of the declared onsite basis
operators, retain the connected correlation in $P/q$. No translation or
short-range assumption is used. This state is an explicitly chosen subspace
mixture, not a claim about a prepared pure state or a thermal ensemble.
An explicit `kind: products` request instead supplies ordered words of
`{factor_index, operator}` operands. Local operator IDs come from the input
model. Repeated factors, odd-odd correlators, strings and closed loops are
legal; the rightmost operand acts first. The existing graded compiler forms
the full action before computing the projected matrix, individual-column
expectations and the mean in P/q. Complex and parity-changing matrix elements
are retained without Hermitian projection. They do not authorize physical
parity-breaking expectations. No path is translated over additional cells.
An optional `connected_split` defines A and B and reports
`<AB>-<A><B>` for each original column and for P/q. In particular,
`V†(AB)V` is not replaced by `(V†AV)(V†BV)`.
Fitted correlation lengths and dynamical responses remain separate capabilities.

Measurements accept explicit regions. When regions are omitted, ordinary
cuts contain all factors in cells below `floor(extent/2)` on each
nontrivial cell axis. A single-factor cut is the fallback when there is more
than one factor but no such cell cut; a one-factor system has no proper cut.
Every output includes the exact region and complement. Finite `Geometry`
owns the ordered physical factors and their inverse index, after lattice
expansion and before operator assembly. All local spaces, Hamiltonians, state
columns and measurement supports consume this same order. Fermionic
regrouping puts the region before its complement, preserves the relative
factor order within each, and applies the graded permutation. It does not add
a second Hamiltonian JW string. Comparing representations requires the same
physical region, not the same integer prefix in two different chains.

For each selected individual solver eigenvector, calculate the full Schmidt
probabilities, entanglement energies and total von Neumann entropy in nats.
For graded spaces, first assess total parity using the product of the declared
local parities in this factor order. Sum both sector weights directly; do not
obtain a tiny minority weight by subtracting the majority from one. Record
both normalized weights, the minority-sector amplitude, the retained state
tolerance and the parity assessment. A minority amplitude at or below that
tolerance is numerically resolved; this is not an exact superselection proof
or a separate bound on entropy error. Ungraded spaces have no such restriction.
Native MPS measurements use double-precision QR factors of the two prefix
parity components to obtain their norms directly, expanding one site tensor
at a time. They use the same minority-amplitude criterion as ED. Nearly
parallel MPS candidates may amplify a minority component when orthonormalized
for MES: an inconclusive amplitude bound triggers a check of the actual native
combination before it enters the objective. The bound alone does not refuse
a valid combination, and no parity projection changes the supplied state.

A parity-mixed column retains its original mathematical Schmidt calculation
under `schmidt_diagnostic`, with `status=diagnostic_only_parity_mixed`; its
physical `entropy_nats`, `schmidt_probabilities` and `entanglement_energies`
fields are null. Resolved columns retain those physical fields. Results also
list applicable and mixed column indices and the subsystem convention. No
projection, parity dephasing, degenerate-subspace rotation or replacement
eigensolve occurs. A subsequent sector-resolved state is a separate explicit
analysis, never a silent rewrite of the retained solver frame. Opposite-parity
degeneracies can otherwise produce convention-dependent pure-state entropies.

Here "parity-mixed" means a pure vector with both even and odd components,
not a statistical mixed state. Combining sector spectra or collecting their
eigenvectors does not form a coherent superposition. GSD counting and a
single-state TEE measurement require no such superposition; an explicitly
selected MES basis search is a different operation, subject to the physical
superselection requirements. Consumer negative controls may inject a
parity-unresolved pure state without claiming that DMRG produced it.
Native solver summaries also expose chain-prefix Schmidt diagnostics. Their
scope explicitly records that no physical fermion-parity check occurs there;
the physical entanglement measurement owns that qualification. These useful
iteration diagnostics remain available and are not silently relabeled as
qualified physical entropy.
Prefix diagnostics record the canonical norm defect of the copy used for
their Schmidt values. For an older prefix record lacking this field, a new
entropy comparison uses the original state's retained canonical norm defect.
The same 1e-8 canonical-form tolerance as the native physical-entropy path
applies; it is not an entropy-error or ground-state convergence certificate.
Missing canonical-form evidence or an excessive defect leaves the value
diagnostic-only and the comparison unresolved. `prefix_canonicality` retains
this evidence.
Canonical legacy boson/spin values remain usable; missing fermion-parity
qualification and missing entropy definitions remain distinct limitations.
Completed historical comparisons reopen with their original recorded view;
a fresh comparison applies the current qualification without rewriting them.
For parity-mixed states, entropy comparisons keep physical `value_nats` null
and read the mathematical value from `schmidt_diagnostic`, recording that
diagnostic source. Completed
comparisons made by the older consumer retain their original null diagnostic;
a fresh comparison can recover it from the unchanged measurement.

An exactly zero Schmidt weight has null entanglement energy, explicitly meaning
positive infinity. No clipping threshold is applied. Small normalization
corrections are recorded and must satisfy the numerical tolerance. Eigenvectors
inside degeneracies are basis-dependent; these are not MES, parity-sector
resolved states by construction, or an identified edge spectrum. A resolved
parity assessment does not establish ground-manifold coverage. The records
leave `gamma`, `edge_CFT` and `chiral_central_charge` null.

Each `measure` request selects its prefixes/supports. Resource estimation
includes archive expansion, selected onsite bases or ordered-product
compilation branches, pair/projected matrices, subspace columns and result/work
arrays before materializing the probes. The optional legacy `memory_bytes`
field is an estimate, not a measurement quota. An underestimated value does
not make a calculation scientifically unavailable or change its q values,
operators or states. C uses the complete calculation's requirements to
coordinate concurrent jobs; temporary lack of physical headroom means waiting.
Keep estimate refinement and actual host capacity separate from scientific
applicability. Improving an implementation or its estimate does not change
the physical model contract.

## Conditional quantities

### Joint ordinary translation and physical states

The optional `sector.translation` selects periodic `axes` and their integer
`momenta`, jointly with the existing diagonal `charges` and `label`. Empty
charge lists are permitted for translation alone. Each generator must preserve
the physical local bases and charge tables, and its graded physical action
must commute with the complete Hamiltonian. An open axis is not a translation
generator. Cylinders can use their periodic axes. Magnetic translations or
gauge-compensated generators are not inferred.

Signed cycle characters give exact dimensions, including short orbits and
fermionic stabilizers. Sparse assembly evaluates representative physical rows;
native iteration remains the same standard Hermitian default/robust calls.
Real characters retain real arithmetic when the represented physical action
is real. Other characters explicitly define a complex128 representation.
Adaptive growth reuses the native block coordinates. Returned archives contain
physical charge-support coordinates for common local, global-word and Schmidt
measurements; they separately record the smaller solver dimension.

`compare_sectors` retains all nonempty momentum dimensions, including omitted
or failed blocks. Optional `charge_label` limits a comparison to explicit fixed
charges. It cannot establish ordering against other charges. `measure` can
select a retained `sector_analysis`: selected columns are restored and aligned
in their physical coordinates without another solve. `compare_sizes` accepts
an ordered `sector_analyses` list of the original comparisons, without an
additional member-experiment selection. Ordinary single-run series use `experiment_ids`.
Both lists may contribute different physical sizes to one comparison, so a
full fixed-charge spectrum and a later momentum union need no artificial
single-source union wrappers. Duplicate instances remain invalid, and each
source keeps its own sector coverage; combining sources does not supply
uncomputed momenta or equalize different physical spectral domains.
The same finite-size owner consumes the original union intervals and coverage;
an anchor's individual momentum spectrum is not substituted for the union.
Nonconsecutive q selections remain explicit missing assessments, not invented
intermediate prefixes. Target-aware size comparisons resolve that same bound
union, including historical analyses, and retain its evidence reference.
Full-space scope and prefix coverage are separate: a union excluding other
charge sectors remains restricted, while an unrestricted union can support a qualified low prefix
without a complete high-energy spectrum. Unretained prefixes remain unavailable;
comparison neither reconstructs them from member runs nor recomputes the union.
Parameter paths/grids currently use individual retained
frames in a common sector, rather than a changing union selection.

Cost planning includes exact block dimensions, native recovery and all declared
window widths, representative-row assembly, orbit metadata and physical-state
reconstruction. A weighted orbit count tightens the transition bound only after
proving the row-count function invariant. Otherwise ordinary fanout bounds
apply. No typical-orbit-length division, precision reduction, expected physical
multiplicity or same-size pilot is required.

### Physical prerequisites

The following are scientific prerequisites, not executable permission flags.
A capability needs its actual qualified estimator and evidence; Boolean claims
from an agent do not implement or validate a method.

| Quantity | Required information beyond the spectrum |
| --- | --- |
| TEE | Qualified estimator; physical region/width sequence; state/sector and boundary conventions; correlation-length and scale checks in 2D |
| S | Covered candidate subspace; oriented cycles; a qualified MES or microscopic-action method; phase and label conventions in 2D |
| T or a measured modular word | Qualified microscopic action or isolated adiabatic path; endpoint homology; framing, phases and nonuniversal corrections in 2D |
| Many-body charge response | A physically identified pair of boundary fluxes, covered low-energy multiplet, periodic parameter convention and mesh/size convergence; a charge Chern number does not determine thermal response or modular T |
| Chiral response | A qualified physical-response or partial-translation method; suitable state/geometry/scales; response or phase normalization and the permitted lift of c_minus |
| Derived c_minus modulo 8 | Measured modular data plus a qualified unitary modular interpretation and dimension, twist and orientation conventions |

A lattice rotation is one possible microscopic operation, not a universal
prerequisite for all S/T methods. Conversely, an arbitrary rotation overlap
does not automatically implement S or T. TEE needs an actual estimator and
appropriate scales; a single ordinary entropy is insufficient. A value of
c_minus derived from measured modular data is dependent on those observations,
not an independent chiral measurement. These distinctions follow the existing
[observable capability audit](../reports/numerical-observable-capability-audit-2026-09-07.md)
and [physical prediction routes](realization-protocol.md#physical-predictions-and-measurement-routes).

The live study tools include finite TEE subtraction, MES search, two-cut
overlap comparison, conditional three-cut S, projected physical actions and
discrete subspace transport and periodic parameter-grid Chern measurements.
These compute finite quantities under their stated assumptions; they do not
infer a topological interpretation or provide a general chiral estimator. The separate
[known-model qualification](../reports/numerical-seven-spaces-nonlocal-qualification-2026-09-11.md)
checks supplied microscopic rotation/shear actions for an encoded toric code
against QuSpin and analytic modular data. That bounded control does not infer
an appropriate action, MES basis or modular interpretation for another model.

`measure(kind="modular_s")` accepts two or three retained MES bases with
oriented physical cycles. `boundary_cycle` gives the primitive winding along
an entanglement boundary in the torus period-generator basis. For example, a
strip restricted along x and wrapping y has cycle `[0,1]` or `[0,-1]`; the
ordered pair `[[0,1],[-1,0]]` has the required intersection +1. The caller must
justify the correspondence with the actual regions: an integer-cycle check
does not verify the geometry. Two cuts return their raw overlap, Gram matrices
and, where the anchor overlaps are nonzero, a phase-fixed representative.
They leave `S` unset: independent label permutations and vacuum/Abelian-anchor
identification remain unresolved. Phase fixing or matrix symmetry cannot
resolve those ambiguities in general, as explained in
[Zhang, Grover and Vishwanath](https://arxiv.org/html/1412.0677v2#S2).
The three-cut route retains its additional assumptions and original estimator.
Neither route orthogonalizes finite MES minima or fits an expected matrix.
The optional `overlap_tolerance` names the Frobenius Gram-defect diagnostic
for finite MES nonorthogonality (default `1e-7`). It does not set numerical
source consistency/rank, anchor resolution or overlap-inversion precision;
those keep the existing `1e-7` input default. All raw matrices and defects
survive a change of this diagnostic. New modular-S requests use this named
field rather than the generic `tolerance`; retained historical requests and
their original evidence remain readable without rewriting them.
At the retained-read boundary, a deterministic small-JSON view maps the old
option to `overlap_tolerance`. The original option also governed numerical
input checks: the view retains that original `input_consistency_tolerance`,
and comparisons carry both sources' precision. Conversion does not assert
that a historical measurement passed today's fixed input check, change its
raw matrices or interpretation status, or reload states. New measurements
apply today's input checks independently. Live calls reject the retired name.
The original ordered measurement dependencies survive archive reopening.
Bound historical MES measurements are reusable directly, including a measurement
whose own source frame belongs to an earlier study. The qualified source run,
prefix, coefficients and physical cycles must match; reuse neither repeats the
MES optimization nor changes its original precision or coverage assessment.
Any `mapping_class` action can similarly select one retained MES basis. Raw
action projection in that frame does not require a U*S^-1 decomposition or a
particular topological interpretation; finite nonorthogonality remains visible.
`compare_measurements(quantity="action_matrix", comparison="refinement")`
compares two such retained actions on the same physical instance, cut and
literal ket operation. Original ED/MPS or MPS/MPS overlap measurements and
candidate Gram matrices establish the cross-frame overlaps. Standard linear
assignment selects a ray permutation from overlap magnitudes; matched overlaps
supply individual phases. The action entries do not select the alignment.
The comparison preserves nonorthogonal MES columns, both original action
diagnostics, matching ambiguity and finite ray distances. Missing overlaps
remain missing. An empirical matrix tolerance does not establish state
accuracy, spectral coverage or an anyon identification. This small-matrix
postprocessing reuses text evidence without loading physical states or
repeating the numerical experiment.

The same entry accepts `quantity="relative_twists"` or `quantity="modular_s"` for two saved
`U*S^-1` decompositions of that operation. Physical ray matching determines
the common column order; every vacuum branch is compared with its matched
branch. For relative twists the tolerance is the dimensionless complex-plane
chord distance; wrapped phase differences in radians are also reported. For
S it is the maximum absolute complex-entry difference in each saved vacuum
gauge. The underlying physical-action comparison receives no such tolerance:
action-entry, S-entry and relative-phase agreement are distinct tests. No
additional phase fit or vacuum selection aligns S. Missing anchors or ambiguous
ray correspondence stay unresolved, and no vacuum or chirality is chosen to
improve agreement. Original state, leakage, approximation and interpretation
diagnostics remain attached. Stable ratios can coexist with inaccurate states
or an inapplicable modular operation, so this comparison alone never qualifies
T or changes an inverse-twist convention into a forward twist.
For different sizes the same entry instead accepts the explicitly declared
column correspondence described under
[finite-size analysis](#finite-size-analysis-of-topological-data); it does not
reuse the same-geometry physical-overlap alignment.

#### Retained cut refinement

The same `quantity="modular_s", comparison="refinement"` accepts two saved
two-cut or three-cut measurements. Hold the Hamiltonian, geometry and each
physical region/oriented cycle fixed. The existing physical-ray assignment
matches each cut independently using its original source columns, retained
Gram matrices and any supplied cross-source overlaps. New ED MES results
retain their source Gram before an optional state-coefficient selection, so
both ED and MPS coefficients refer to the recorded original coordinates.
A plain `mapping_class` measurement without MES or state-coefficient selection
can supply its already measured source Gram through `overlaps`; this does not
require its image to preserve the source span. A missing metric is not
reconstructed by inverting a selected MES basis or assuming orthogonality.

The measured permutations act on the raw cut overlaps before their original
phase convention and three-cut solve. S entries and discrepancy tolerances
do not determine correspondence. Matching ties remain unresolved; finite ray
distances, Gram defects, anchor and solve-conditioning failures stay visible.
Two-cut comparisons remain phase-fixed overlaps with unresolved S identification.
Three-cut comparisons retain the original conditional interpretation. Agreement
is an empirical finite difference, not an accuracy certificate or bulk limit.
This uses retained small matrices, with no state load or repeated MES search.
Different-size comparisons retain their caller-declared `basis_column_orders`.

#### Native physical actions and numerical precision

Native MPS `mapping_class` measurements may explicitly set
`permutation_max_bond` to limit TeNPy's SVD rank during adjacent physical
swaps. Omission retains every nonzero singular value. This option applies
only to permutation measurements, not the DMRG solve, local gates, TEE or MES
search. All arithmetic stays double precision. Original tensors are unchanged;
planning includes their storage and the full SVD workspace before truncation.
There is no automatic cap derived from a memory estimate.

A complete reversal of a non-fermionic chain uses TeNPy's native tensor
inversion when the selected cap does not bind the source bonds. This reverses
the existing bonds without intermediate rank growth or SVD truncation; its
estimate follows that actual route. Graded chains and binding caps retain
the qualified adjacent-swap route and its original diagnostics.

When a swap discards weight, `approximate_physical_projection` retains the
complex matrix, source/image Grams, leakage and per-candidate discarded-weight
sums. `compressed_image_checks_status` describes the compressed images;
it does not qualify the requested physical unitary. Native normalization,
small discarded weights and a small matrix-element change alone do not
certify leakage accuracy. Check both the selected complex observable and its
physical diagnostics under refinement or against an untruncated reference.
The existing action comparison preserves these approximation diagnostics and
does not upgrade generator decompositions or select S/T. This accuracy choice
is independent of source-state convergence, spectral coverage and the
physical validity of the supplied operation.

Candidate-coordinate contractions carry their binary64 roundoff scale through
`C_left† G_cross C_right`. A nearly unit final Gram matrix does not erase the
cancellation from large coefficients on nonorthogonal original candidates.
The existing numerical precision owner estimates entry errors from coefficient
magnitudes. Comparison also accounts for the independent physical contractions
behind the retained Gram and cross-overlap records: it uses the same `1e-10`
numerical consistency scale as retained-overlap entry reconciliation, scaled
by each small matrix's Frobenius norm (at least one). This consistency margin
is added to the coordinate-product estimates before the Hermiticity,
joint-Gram positivity, ray-distance and matching checks. It is independent of
the empirical observable-comparison tolerance and does not change any retained
matrix, state-solver precision or MES basis. An ambiguous ray assignment may
retain a diagnostic matrix difference but cannot report `within_tolerance`.
Native action projection separately propagates its coordinate-roundoff
estimates through the Gram inverse and leakage subtraction; the comparison
consistency margin is not a new leakage bound. Raw overlaps remain unchanged. A precision allowance can
explain a small negative squared distance, but cannot lower the reported leakage
upper estimate or change the empirical matrix tolerance. Materially inconsistent
data remain rejected. These are floating arithmetic estimates, not certified
tensor-contraction, variational-state or TQFT error bounds.

The same coordinate estimate follows retained MPS span averages into correlation
analysis, with each first/second moment scaled by its own operator norm. A pure
candidate does not inherit an unrelated span's conditioning. Completed historical
analyses keep their recorded results; new analyses use their bound original data.

Physical action steps apply to ket columns in listed order. A factor
permutation is a gather map: destination factor `i` receives source factor
`order[i]`. A geometric old-to-new site map therefore needs inversion before
submission. The public action schema, numerical role and new action results
state this convention explicitly; transport endpoint actions use it too.
Original records remain unchanged, and a declared cycle action or framing
does not validate the physical interpretation of the supplied permutation.

An explicitly justified generator action can use
`measure(kind="mapping_class", generator_product="S")` or `"U*S^-1"` with one retained
MES basis. The measured matrix is `V† A V` in that same basis, not an overlap
between independently labelled cuts. A direct S action fixes the MES phases
and common action phase from each possible positive vacuum row. It retains
complex S and conditional dimension estimates, but no U, T or spins. For
U*S^-1, the additional diagonal-U premise supplies a conditional decomposition
for every possible vacuum anchor. Zero anchors and failed symmetry/unitarity checks remain
unresolved diagnostics. Relative twist candidates do not determine a physical
vacuum, anyon labels, chirality or the common phase of U. In this raw candidate
record top-level S/T remain unset. Establish the action direction: a transformed bra corresponds to the
inverse ket action. The honeycomb rotation route of
[Zhu, Sheng and Haldane](https://arxiv.org/html/1305.2255) supplies one physical
application of a generator word, not a generic interpretation of any rotation.
Relative twists have unit modulus by construction. The recorded
`generator_product_frobenius` is algebraically the S-unitarity residual;
neither diagnostic independently validates the physical T interpretation.

The research agent can deliver a physically supported choice through the
existing `analyze(modular_interpretations=[...])` interface. Each entry selects
one retained `measurement` and `vacuum_column`, with a `reason` for its physical
basis, action and vacuum convention. The frozen analysis retains the source
binding, selected complex S, relative twists when measured, conditional
S-derived dimensions and original source status. It performs no new state
load, solve, target fit or projection repair. The raw measurement and all its
branches remain unchanged. An unresolved vacuum can stay unselected; source
failure or a diagnostic-only decomposition does not become qualified merely
by selection. Direct S and three-cut S still deliver no twists or absolute T.

Analysis and history readers check this selection against the original small
measurement record at their existing evidence boundary. Target comparison
keeps prior interpretations next to all raw branches and binds their original
analyses; it neither chooses a vacuum from the target nor silently discards a
conflicting physical interpretation. This is a physical assessment of finite
evidence, not exact category verification or automatic scientific admission.

For nonorthogonal MES, physical span leakage is the distance of the transformed
columns from the original span, obtained through standard SVD. Report the
source and transformed Gram defects and raw projected-matrix unitarity
separately. A full-rank normalized frame whose Gram matrix is preserved and
whose span has negligible leakage returns `finite_overlap_projection` when
only finite nonorthogonality prevents an orthonormal projection. Its generator
decompositions remain `finite_overlap_estimates`, with none promoted to a
numerically qualified conditional candidate. An analysis may select a finite
branch with its physical reasoning and original status; selection does not
change its numerical qualification. Rank loss, norm/Gram changes and actual leakage
remain failed subspace checks. Report the Gram condition number; finite-data
comparison uses the stated physical/reference precision rather than treating
every finite overlap as a solver failure. The diagnostic orthonormal span never
replaces the MES columns or repairs their raw projected matrix. Independent physical controls and finite
counterexamples are recorded in the
[ED science closure report](../reports/numerical-ed-science-closure-2026-09-14.md).

ED and native MPS `mapping_class` both accept an explicit `tolerance` for
the empirical projection and optional generator-decomposition checks. Their
defaults remain 1e-7 and 1e-6 respectively; the contracted Gram route retains
its cancellation allowance. When its floating leakage interval straddles the
requested tolerance and the other frame checks pass, it returns
`unresolved_projection_precision`, not a detected subspace failure. The
original `leakage_frobenius` upper estimate, central estimate, lower estimate
and squared cancellation allowance remain available. This is an arithmetic
resolution limit, not evidence that a more accurate variational solve is
needed, and does not automatically qualify a modular candidate. The result records the selected tolerance, raw
matrix, measured defects and `span_rank_tolerance`. The latter is a singular
value threshold derived from binary64 SVD precision for explicit ED columns,
or from the Gram roundoff and supplied overlap-error floor for native MPS.
Changing the empirical check does not choose the rank or change raw values.
Gram data may lose a direction still resolved by explicit vectors; a looser
check cannot recover information below that input precision.

The projection tolerance is not an error bar or a requested accuracy for the
state or final topological data. It cannot relax physical-gate unitarity/parity
checks, native canonical precision or Gram Hermiticity. The ED/MPS gate check
uses 1e-9 and the native action retains its 1e-6 canonical check independently.
Physical discrimination uses the actual finite defects, measured refinement
and applicability; a passed numerical check does not certify modular meaning.

MES basis independence includes optimization direction precision. A positive
projective tangent curvature and a small entropy gradient can leave a shallow
minimum poorly localized. The projective Hessian is the analytic derivative of
the existing cached quartic purity and normalized Renyi-2 objective. It removes
radial/phase directions; it does not use a finite-difference step or change the
standard SciPy optimizer. Positive curvature must exceed the retained
`tangent_curvature_resolution_estimate`, an evaluation-scale estimate for the
small coefficient tensor, not a bound on physical-state or contraction error.
Native MPS cache construction first forms an orthonormal physical working
basis whenever the candidate Gram differs from identity beyond binary64
roundoff. Quartic whitening of moderately nonorthogonal coordinates can
otherwise manufacture curvature on an exactly flat entropy manifold. The
original candidate metric and coefficient map remain intact; measured MES
minima are not orthogonalized. An already orthonormal frame avoids the extra
native sums. Flat-manifold controls and true shallow minima in different
coordinates qualify this representation independently of optimizer stopping.
The local gradient divided by curvature minus that resolution, with a
binary64 gradient floor, remains conditional on the Hessian describing the
nearby basin. Flat, negative or unresolved curvature is not a qualified
minimum. Candidate bases require their smallest singular value to
exceed both `basis_rank_tolerance` and twice the aggregate coefficient
error estimate. Genuine nonorthogonal minima remain eligible. Repeated samples
of one minimum retain the best localized representative; all native attempts
and rejected-combination counts survive. A whole-cloud singular-value upper
estimate and the most accurate possible column set can reject every candidate
combination before allocating its output. This accounts for the complete
combination set without a hidden cap. These checks do not certify the basin,
global optimization or ground-space completeness. A numerical agent can
distinguish a need for tighter optimization from a need for more independent
starts using the retained direction and discovery evidence.

For q normalized coefficient columns the SVD rank threshold is
`64 * eps64 * q * sqrt(q)`, independently of optimizer stopping. The numerical
orthogonality label uses `norm(B.conj().T @ B - I, 'fro') <= 1e-8`; the raw Gram
matrix and defect always remain available. This label does not establish
physical applicability or requested modular-data accuracy. Neither change
orthogonalizes or replaces a measured MES column.

Duplicate candidates are grouped by their phase-independent perpendicular
ray distance at the retained `ray_clustering_tolerance` of `1e-5`. This is a
grouping resolution, not an exact count of entropy minima or of ground states.
Poorly localized approximations to one minimum may form several groups;
their direction errors still participate in every basis-independence check.
Repeated discovery alone cannot remove that uncertainty.

When all BFGS starts leave no qualified basis, the same measurement may refine
an early-stopped candidate with standard SciPy LM applied to its gradient.
Only positive-curvature endpoints without failed direct-purity checks are
eligible; directions already resolved at the existing ray-clustering scale
are preserved. An exhausted BFGS iteration allocation is not restarted.
The retained endpoint is reused. A native LM success flag cannot qualify a
minimum: the normalized gradient, projective curvature, independent direct
purity and basis-independence checks apply again. A rejected or less accurate
return leaves the original candidate and explicit refinement diagnostics.
`max_iterations` limits BFGS iterations and configures the separate LM function
call allowance with the same numerical value. They are different native units:
`iterations` and `native_success` retain their BFGS meanings, while `refinement`
records the configured LM option, actual function evaluations, physical checks
and selected result. This fallback does not establish global MES completeness
or improve the supplied many-body states. A request already yielding a usable
basis makes no LM call.

Every prospective isolated stationary minimum still requires agreement with
direct physical-state purity before acceptance. For the positive cached and
direct purities, `abs(P_cached-P_direct)/max(P_cached,P_direct)` must not exceed
`1e-8`, independently of `mes_options.tolerance`. Retain the absolute
`direct_purity_difference`, `direct_purity_relative_difference` and the shared
`direct_purity_relative_tolerance`. This compares two computations of the same
state; it neither estimates variational-state error nor bounds TEE. The same
check applies to a refined optimizer endpoint. Small absolute purity cannot
hide a large relative contraction discrepancy.

Native MPS MES preparation separately retains its `1e-8` default for input
normalization, canonicality, parity, Gram and direct-combination consistency,
recorded as `candidate_state_tolerance`. These checks do not tighten or relax
when the optimizer setting changes. ED retains the source frame's recorded
quality checks. `mes_options.tolerance` controls optimizer stopping and the
normalized-gradient stationarity check, independently of curvature resolution,
ray grouping, coefficient rank and numerical orthogonality; it is not a solver accuracy or
physical-observable error bound. Finite MES nonorthogonality remains measured
data, not a reason to orthogonalize the selected minima.

Attempts already failing the
gradient or isolation check retain their coefficients and diagnostics, with
both direct-purity discrepancies null; they do not reconstruct a full MPS for a
check that cannot qualify them. A skipped check is not agreement or convergence.

`measure(kind="chern")` consumes rectangular `grid_experiment_ids`, two ordered
`grid_parameters` and their positive exact-expression `periods`. Grid
coordinates increase within one period; the first grid point is `experiment_id`.
All inputs belong to one physical family varying only those parameters, with
the same factor coordinates and selected sector. The last point is not a
duplicated endpoint. Before overlaps, exact local-product identities check
H(parameter + period) = H(parameter) at each sampled seam, so no redundant
endpoint eigensolves are needed. A family needing a nontrivial large-gauge
identification is outside this identity-seam implementation.

The determinant of each standard-SVD polar overlap supplies the oriented
Fukui--Hatsugai--Suzuki link. Principal plaquette phases give a discrete integer;
singular links and branch-cut failures remain unresolved. Each point retains
its original gap, coverage and residual/separation evidence. The implementation
leaves continuum Chern number, Hall conductance and chiral central charge unset.
Independent grid refinement, adequate physical spectral support and finite-size
analysis are required to interpret the finite result. An integer on a coarse
grid can be an aliased answer even with nonsingular links. Qualification uses
analytic band-degree controls, arbitrary multiplet gauges, opposite chirality,
coarse-grid counterexamples and public physical-frame/history consumers.
See the [periodic ED report](../reports/numerical-periodic-ed-qualification-2026-09-14.md).

`measure(kind="transport")` consumes ordered `path_experiment_ids` beginning at `experiment_id`,
with one common prefix count. Every point must have a computed original frame
in the same geometry, product-factor basis and selected sector. Ordinary experiments
may change declared physical parameters. Identity endpoint closure requires
identical physical endpoint documents; otherwise the caller supplies the
physical unitary action mapping the final frame into initial coordinates.
Compressed coordinates support identity and explicit spatial-permutation
closure. Source, path and endpoint frames are embedded in the exact union of
their physical coordinates; amplitude leaving the source sector remains
visible. Unsupported local gates remain unavailable.
Optional state coefficients are a complete unitary change of the initial basis,
allowing the same holonomy to be reported in a qualified MES frame. They cannot
truncate the retained span or repair nonorthogonal candidate minima.

The measurement retains all ordered run/spectral bindings, each sample's
original gap assessment and its conditional residual/separation state-precision
estimate. It loads one full archived frame at a time and copies only selected
columns into the path; preflight counts retained path columns, the largest
archive load, action/link workspace, output and prior resident allocations.
Array loading and each expensive link expose start/return/failure observations.
The optional measurement tolerance defaults to 1e-7 and does not change the
original eigensolver tolerance or the physical unitary checks.

Adjoint polar overlaps give forward geometric transport with explicit endpoint
identification. Singular overlaps remain unresolved, without arbitrary null-space
completion; endpoint leakage remains a separate physical error. Computed
holonomy, sampled gap/state precision, path refinement, gaps between samples,
finite-size dependence and modular interpretation are separate conclusions.
An action label, including a composite generator product, requires a declared
oriented cycle action and framing on a
two-dimensional torus; labels do not prove Hamiltonian intertwining or the
mapping class. Freeze/reopen validates every path source in its original order.

## Execution, review and evidence

`create_experiment`, `run`/`submit`, `measure` and `compare_sizes` bind separate scientific
operations. `guide` describes capabilities and attempts without selecting or
enforcing research order. C receives one frozen experiment; its existing
numeric observations, startup/periodic review reminders and logs support agent
review. Estimates do not stop a running computation. The numerical agent
interprets convergence, coverage, output and physical significance.

Each experiment retains its physical instance and numerical settings. Every attempted
run retains its original outcome and any arrays, spectrum and quality evidence.
Measurements bind the retained source run; size analyses bind selected experiments
and outcomes, including missing coverage. `analyze` freezes all attempted runs
and separately requested observations/analyses. Post-freeze mutation is refused;
a subsequent context can consume the original blind history.

Historical batch reports, embedded/linked prefix payloads and completed C
collections remain readable through the existing handoff readers. Their
original policies and evidence are not reinterpreted or rewritten. New task
preparation refuses the retired `first_round` policy and CLI flags. Existing
old jobs retain their frozen source and C collection; no new batch execution
or compatibility wrapper is provided.
