# Current architecture

This document owns the live system shape. It does not restate historical
implementation chronology; dated reports and ADRs retain that record.

## 1. Scientific vertical

The current theory architecture is the direct image of one scientific loop:

```text
proposal                 untrusted, method-labelled
  |
  v
exact completion         complete N/F or N/F/R for the asserted profile
  |
  v
exact verification       qualified verdict for the frozen complete bytes
  |
  v
identity/equivalence     exact deduplication at the declared scope
  |
  v
retained evidence        content-bound, root-last, reopenable
```

No stage may infer a stronger claim from a prior stage's success. In
particular, proposal success is not category existence, verifier success is not
novelty, and one pair decision is not a global quotient.

## 2. Live owners

The live Python code is under `prototype/autotqft/`:

| Package | Responsibility | Main public boundary |
| --- | --- | --- |
| `search` | method-neutral candidate envelope and exact finite-symmetry constructors | validate/build parameter candidates; construct complete family data |
| `completion` | request/bundle accounting and deterministic materialization | bind the existing solver quantifiers and complete supported proposals into one exact batch |
| `verification` | complete-spec validation, shared scalar/matrix execution, and typed receipts | `closed_object.execute_closed_presentation`; freeze or reopen one complete presentation |
| `identity` | based-ring spine, gauge lattice, complete scalar SP2 and scoped cyclic source orbits | compute or validate identity at the declared scope for the same complete proof |
| `evidence` | canonical JSON, references, atomic files, and retained result | run or reopen one complete finite-symmetry result |
| `backends` | runtime adapters and scoped exact kernels | observe the configured exact runtime; evaluate explicitly supplied finite operator questions without assigning category or phase evidence |
| `lattice` | v2 model-definition interpretation, independent of the theory loop | `Geometry`/`expand_domain`, `LocalSpace`, `resolve_terms`, and unified `interpret` |
| `realization` | category input, lattice proposal, physical handoff, numerical study and frozen comparison | Public readers; separate proposal, numerical and comparison roles; `study_handoff` joins; complete and partial numerical consumers with independent execution |

Development ownership follows the [three-session agreement](FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation),
not the number of runtime scientific agents. Numerical methods maintains C/D
algorithms, execution backends, resources, task lifetime and qualified recovery;
full-chain development integrates workflow and historical-reader consumers
and organizes F research. Candidate-specific size and method selection, solve
scheduling and initial analysis remain with isolated numerical roles and their qualified
deterministic policies. Theory handoffs preserve complete N/F versus N/F/R,
verification and identity scope; physical interpretation is a separate consumer.
Public interfaces and physical representations may evolve through
[implemented, validated proposals](FULLCHAIN_PARALLEL_WORK.md#public-contract-evolution).
Full-chain coordinates acceptance; changes to category meaning need theory
co-review, not a transfer of the interpretation implementation into theory.

The small `realization.category_input` consumer calls the public evidence
reader and inspector. It preserves complete data, construction parameters,
origin and claim scope without changing the theory owners or the physical
model language. `evidence.finite_symmetry` also owns the bounded v3 construction
catalogue and original-byte member reader; it never reconstructs missing
construction artifacts. `verification.scalar_spec` owns the exact all-label
abelian-group/N predicate. The exporter checks recorded cyclic-factor label
coordinates against complete N, with the bounded V4 presentation-order
fallback when no supported recorded map exists. This separates recorded reads,
new group enrichment and physical claims without a second evidence framework.
The exporter also calls the public `identity.spine` invertible-object and
adjoint/universal-grading queries on complete retained N. They need no full
subring enumeration or new F/R verification. Neither group defines a categorical
or microscopic symmetry action.
The same exporter consumes `search.scalar_subcategory.braiding_transparency`
for optional scalar double-braiding data. Its existing exact-product owner
can forbid native execution: products outside its qualified rational/48th-root domain leave
only this diagnostic uncomputed. Other errors propagate. No mathematical
algorithm is duplicated in receiving, and complete data, original proofs and
physical interpretation retain their separate meanings.
For fresh public dihedral/S3-double sources, `completion.representations`
returns optional module coordinates and complete scalar splitting bases from
the same construction. The separate module-reconstruction helper is retired.
`search.representation` records them with the complete construction; the same
category-input exporter reads only those retained bytes as
`construction_group_and_modules`. Group definitions, source labels, underlying
vector-space bases and group actions on those vector spaces are not categorical
or physical symmetry actions. This optional record gains no independent
mathematical authority from its byte binding. Its optional `fusion_basis`
supplies every injection, module Gram and inverse-norm scalar coordinate-metric
candidate in the same basis as F/R. The fixed public S3 constructor applies
the positive scalar change of fusion basis to all F/R entries and injections,
yielding identity fusion metrics; its low-level default preserves the original
gauge. Exact coherence, identity and the existing physical interpreter still
check their own complete propositions. Python owns the bounded quadratic-input
normalization; independent QQBar/C6 qualifies its full output. No new physical
profile or generic basis-change framework is introduced. Old records are not
enriched or regauged by current-constructor replay.
The full-subcategory owner can carry supplied parent modules and fusion bases
through the same construction record. It checks all parent labels, channels
and matrix shapes before restricting the original coordinates. Retained-root
selection reads this optional data only when that operation requests it; the
construction group does not identify the child's whole representation category.
`evidence.finite_symmetry.inspect_retained_result` checks the complete recorded
proof and identity in one fresh transaction. Its optional prior summary is a
comparison hint. Public retained-root selection reports unreadable evidence
separately from absent categories; programming and resource failures propagate.
Its [development input](design/category-proposal-input.md)
does not infer a physical TQFT, implement a solver or create a new admission
boundary. `realization.tqft_interpretation` separately checks selected pointed-V4
positive-ribbon profiles: historical strict sign data, or exact fourth-root
F/R including nontrivial associators. Its self-dual scalar positive-cup profile
also derives dimensions, modular data and conditional genus, TEE and central
charge predictions with exact unitary/ribbon checks. Unsupported gauges or
scalar domains remain explicit nonpredictions. It derives conditional physical data
after public category verification; it owns no coherence verifier. Its scalar
ordering and output encoding reuse the public `backends.exact_algebraic` owner,
preserving reduced number-field coordinates. Conditional TEE comparison uses
the same exact scalar domain before converting the logarithm to binary64.
`category_handoff` connects actual category-program validations to a prepared
lattice task through public readers and existing writers, preserving all
recorded outcomes. Category validation exposes immediate same-run identity
feedback; the handoff owns no verifier or identity algorithm. The public cyclic
N/F reader is delivered; broader matrix/F-only lattice receiving and
external-native input adapters remain consumer work.
`proposal.prepare_proposal` binds the supplied formula, physical
model and assembly declarations without inferring source fidelity or a phase.
`numerical_input.prepare_numerical_input` transports the existing v2 definition
to neutral identifiers and excludes source metadata. It implements the physical
input boundary only; numerical algorithms and agent access controls remain
separate. Its dependency is the public lattice interpreter, with no theory or
numerical-reference imports.
`lattice_task` prepares read-only research inputs through the public exporter.
It stages the advertised original construction members through the public
artifact reader and maps them to flat task resources. The optional resource
index points to the category view for typed structures; it carries no second
copy of those data and no scientific authority. Provenance-only implementation
references grant no source access. Shared historical proposal reopening
preserves original view bytes while accepting absent additive enrichment.
`lattice_program` owns scoped draft authoring, definition checks, frozen
proposal versions and lattice proposer decisions through the existing DSH worker.
It calls public lattice/proposal consumers and
imports no numerical reference or private theory implementation. Its DSH
`action` verb copies only the existing physical interpreter's source closure
into the confined diagnostic runtime, returning selected complete exact columns
through the research writer. It adds no operator semantics or solver.
The program's DSH
manifest lives under `integrations/dsh/programs/lattice-proposal`; the worker
serves it alone, outside the category registry's free-exploration union.
The optional frozen `research_policy` resource controls new literature access
through the same task/program owners. Feedback preserves it; imported histories
retain their original permission as context without overriding the destination.
`lattice_research` supplies its public arXiv retrieval and short confined
Python diagnostics. Original sources, copied inputs, generated code, outputs
and nonresults remain research material; they have no independent-check or
numerical-evidence authority. The first execution backend is macOS Seatbelt,
with read/write grants, denied network/children and clean environment. Missing
backends return unavailable. This capability does not change the physical
contract or grant research tools to the numerical role.
`backends.operator_algebra` supplies finite tensor-operator expansion, equalities
and real linear coefficient solving. Its public `evaluate` boundary takes explicit local
matrices, ordered factors, named operators or relations and an optional coefficient span, with a
caller-supplied exact scalar parser. It has no category, lattice-family or
phase-decision dependency. The three optional verbs in `lattice_program` reuse
the existing confined worker and research writer; their retained queries bind
the kernel source. `algebra_expand` exposes ordinary tensor expressions with
all parity strings, explicit local basis matrices and support. The
[operator interface](design/examples/operator-algebra-research-guide.md)
defines residuals, graded embeddings and work budgets without dimension or
factor-count whitelists. This does not
make an exact relation or a conserved quantity a proposal-admission condition.
Mathematical construction research uses those existing lattice tools and the
independent `proposal-check` role. `realization.symbolic_evidence` only reopens
completed experiments from the retired symbolic program. It preserves the old
source/request/output bytes and context; its receiving audit exposes known
unconsumed obligations without requalifying historical pass labels. Binary
references survive feedback and research continuation as ordinary opaque data.

The fixed-field producer, dedicated symbolic role, complete-spectrum kernels
and symbolic-owned numerical/decomposition entry are retired. Optional
calculations use established mathematical libraries in the existing confined
research process. Physical assumptions, exceptional parameter sets, projection
and approximation scope belong to the question and its independent check;
no new restriction enters the lattice contract or numerical admission.
`PauliAlgebra.jl` still owns signed Pauli phases and generator reconstruction
for the numerical interval counter's explicitly selected native qualification.
`realization.pauli_count.native_reference` owns that confined invocation.
Numerical code retains coefficient ordering, complete count/interval evidence,
perturbation bounds, eigensolvers and precision checks. No symbolic agent is
required to run or collect numerical work.
See the [mathematical research design](design/symbolic-study.md).

`construction_research` reopens selected construction-principle research
prefixes and appends exact-version feedback or reuse inputs for a fresh proposer
session, including explicitly cited model/response context and its dependencies.
`recall` searches this frozen catalogue and current-session principles
with transparent lexical matching and complete pagination, including failures
and withdrawals. The `principle` verb uses the existing research writer for claims,
assumptions, derivations, sources and reasoned successor decisions. Research
imports install no code and carry no phase/admission authority. The physical
lattice contract and numerical input remain unchanged. The current handoff
supports selected prefixes or every recorded principle of an explicit run,
preserving indexed ancestors, exact-version feedback and unsuccessful notes.
Whole-run import merges duplicate versions and their checks without ranking.
This is a supplied catalogue, not global knowledge search or autonomous program
adoption; see the [construction research boundary](design/lattice-proposer.md#construction-principles-and-scientific-self-evolution).
`proposal_check_program` owns the separate check-producing context, explicit
subject task, confined calculations and existing scoped report output. Its
generated checker remains unqualified; mathematical independence, adequacy
and scientific acceptance require separate claim-selected qualification.
It imports no whole proposer history and owns no model or numerical study.
Optional `principle.check_request` binds a construction question and selected
materials. `research_loop.run_construction_research` routes those exact subjects
through the same check role and full-history feedback writer before model
selection. `research_decision` also allows a fresh research context without a
model, principle or check: the original task, recorded intent and complete
history supply the continuation. The lattice proposer owns method selection;
the driver supplies no scientific recipe. Explicit pause/completion stops the
route, while allocation exhaustion remains operational. It retains all requested outcomes, exact-version responses and
remaining operational allocation. Explicit model selection keeps the existing
candidate route; construction checks confer no numerical eligibility, checker
qualification or program-adoption authority.
Retained programs can be selected directly by `lattice_program.calculate` with
new inputs, using the same confined execution owner and immutable records.
This adds no program installer, research manager or numerical planning owner.
Both the lattice proposer and check role can select exact physical Hamiltonian
columns through `lattice_research.physical_action`, which retains the existing
interpreter's source closure and complete destinations in confinement. The
check role owns its selected inputs and records. A shared interpreter is the
implementation side of conformance, not an independent source oracle or phase
assessment; its use does not qualify a generated checker.
`numerical_program` separately owns numeric-policy input, frozen instance plans,
execution through `dense_reference` or the qualified `low_energy` consumer,
and immutable initial analysis. It exposes
only physical inputs and its own results. The fresh DSH `numerical-study` role
has no other-role, arbitrary-file or supplied-code tool. The declared tool
boundary has actual CLI controls; it is not an OS sandbox. Run accounting keeps
numerical results, lattice revisions and category verification distinct.
The optional `mps` owner uses the shared local-product compiler and exact
diagonal-charge proof with TeNPy's native finite MPO/MPS and two-site DMRG.
It preserves physical chain/JW order, explicit additive/parity sectors,
retained-state refinement and local/string/prefix-entropy measurements. Optional
explicit same-model/sector orthogonality references use the native DMRG
projector, with energy-origin handling and measured final overlaps. Their
original tensors are frozen C inputs and included in memory planning; they
do not establish a level index or complete manifold.
`mps_observables` owns physical-region rearrangement, Schmidt entropy,
candidate-MPS cross contractions and explicit permutation/local-gate actions.
Candidate local/string products use native `mps.operator_matrix` environments;
the actual Gram metric controls span averages and basis-independent scalar
contrasts. Dependent candidates retain their raw matrix elements without a
silently reduced or invented ensemble.
It reuses `topological_observables` for entropy subtraction, SciPy MES search
and conditional modular interpretation. It constructs no full ket and owns
no DMRG candidate-discovery or phase-classification policy.
The MPS trial comparison reports energy, state and measurement differences without
ground-space certification. The method is independently callable. Complete
resource planning, public plan/run/measure, retained-state history/refinement
and C's prepared computation closure are connected and qualified. Actual
C lifecycle and selected cost-aware ED/DMRG research choices have separate
receiving evidence; method-side tests do not establish broader autonomous
reliability. The [candidate-space receiving](reports/numerical-mps-candidate-research-2026-09-16.md)
separately checks one actual role's candidate completion, MES and physical-action
decisions; it does not qualify general MPS research or thermodynamic inference.
`resource_read` supplies pure exact JSON selection and pagination to the
existing role readers. Each role authorizes its own resources and page limits;
the helper has no filesystem, category or scientific-policy dependency. The
numerical reader shares one page allowance across a batch and preserves each
selection's original binding, per-value limit and continuation. Unused space
from short selections is available to longer selections within that allowance.
Detached C includes this small utility in its declared numerical source
closure, without importing lattice research inputs.
`numerical_program.plan` owns individual instance/method choices and freezes
solver allocations. `run` executes that choice; `measure` reuses retained states
on explicitly selected prefix counts and supports; `compare_sizes` freezes an
explicit comparison and optional declared scaling assumptions. Failed attempts
and unresolved windows remain available for further independent research.
`compare_measurements` compares retained ED/MPS region entropies and finite
TEE combinations through the same derived-evidence/history owner. It loads no
state, keeps fixed-problem refinement, same-state region contrasts and separate
boundary/size families distinct, and retains the original precision and sector
context. Empirical agreement is not a convergence or thermodynamic certificate.
`analyze_correlations` consumes retained literal first and second moments in
the same owner. `observables` computes raw/connected finite structure factors
and optional conditional directional second moments, with explicit pure-state
or normalized-projector selection. Geometry supplies the physical positions;
no state loading, Hamiltonian compilation or automatic decay fit is involved.
`spectral_window` owns complete/partial prefix evidence; `finite_size` owns
geometry comparison and conditional extrapolation. `observables` owns
parity-even local/pair projections and ordinary EE/ES, including ordered
supports and fermionic grading. Measurements bind original run evidence;
selecting a prefix never certifies a complete ground manifold.
The numerical foundations increment adds explicit coherent state selection,
ordered products/strings and common TEE, MES and conditional S/T measurements.
`topological_observables` owns finite entropy subtraction, multi-start MES,
three-cut interferometry, projection of an explicit microscopic action and
discrete parallel transport of ordered subspaces with endpoint identification,
and determinant-link Chern measurements on periodic physical parameter grids.
It retains geometry, state, phase and overlap-conditioning obligations. The
public tool binds all prior MES dependencies while preserving compact spectral
references. No benchmark recipe reaches an agent.
`conserved_sectors` verifies exact diagonal charges and generates ordinary
sparse blocks in the geometry-owned product order. Direct selected-sector
generation avoids a full-space index array. `observables` can form Schmidt
blocks on explicit physical coordinates, including fermionic signs, without
lifting into the full space. The same blocks serve EE, finite TEE and MES.
Public plans, archives, frozen history and measurements retain verified-sector
coordinates and their conditional coverage. The ordinary measurement tool
binds every retained path point, sampled spectral assessment and endpoint
request. It preserves singular links, closure leakage and unresolved path/size
convergence; a computed holonomy does not identify a modular operation.
`translation_sectors` adds ordinary lattice characters jointly with the same
diagonal charges. Exact signed cycle counts determine block dimensions;
representative-row assembly and physical-state reconstruction share the
geometry, graded operator and archive owners. All other momenta remain visible
in sector comparison. Measurements can select a bound union, and
`compare_sizes` can consume those original unions without another solve.
The Chern consumer requires one physical parameter family and exact sampled
periodic seam identities. It keeps discrete integrality, link conditioning,
sampled spectral support and unresolved continuum/size limits separate.
`Session` retains text and bound array references; ordinary measurement loads
the original qualified frame without another eigensolve or physical
revalidation. Explicit `low_energy_run.reopen` remains the physical audit path.
Numerical estimators account for the selected solver/probe/observation buffers,
runtime headroom and prior native allocation shapes within the worker process.
The [batch retirement](reports/numerical-batch-retirement-2026-09-11.md) removes
`first_round`, its policy/CLI, automatic observation bundle and C execution
branch. Historical batch reports retain read-only support in the existing
handoff readers. No replacement workflow module or compatibility wrapper is
added. The numerical agent selects explicit operations; inspection and final
freezing do not fit a size model.
The [numerical execution design](design/numerical-input.md#numerical-execution-and-scheduling)
separates scientific planning, a small execution tool and solver processes.
Long numerical jobs require compute-side ownership
independent of agent sessions, control connections and inference services;
prefer an adapter to an existing execution backend over a second scheduler.
`numerical_execution` owns the local tmux driver, shared CPU/memory admission,
one job's fixed stages, observations, controls and complete output collection.
It has no cross-job queue or inference service. A deferred request stays
prepared for an explicit later submission. Cross-job dependencies belong to
the numerical driver or an existing batch backend; the numerical agent/harness
owns review timing and interpretation. Private-memory observations avoid
double charging resident pages while full reservations remain charged to the
pool; missing observations grant no extra capacity.
`numerical_jobs` connects the physical research context to a trusted local
pool. The agent can select experiments after startup and submit each frozen
plan to one existing C job. Its small local connection records submitted job
identities for reconnection; it stores no scientific judgment and schedules no
research. Collection
retains original producer outputs and private C requests, then exposes bound
results to the same numerical research context. `study_handoff` checks every
experiment/request/result/analysis join, including explicit research inputs and
original history. Historical collections retain their original assurance and bytes.
`study_handoff.reopen_numerical(stage="research")` reopens an unfinished study
checkpoint. The trusted launcher restores those original bytes into a fresh
numerical context; C still holds only job identities and operational state.
Inherited request errors remain available separately from the new worker's
errors, so repeated continuation preserves history without recounting failures.
The existing DSH run surface follows C's due times and requests output review
from the same numerical agent. It does not select experiments or submit,
acknowledge, collect or cancel jobs itself. Accepted computation survives
provider/session failure; there is no separate agent dispatcher.
Synchronous `run` remains available for bounded experiments. Each submitted
experiment is one whole stage for `stop`; there
is no solver resume, live parameter edit or reboot recovery. Subsequent
scientific choices belong to the numerical agent, within its research budget.
`numerical_jobs.preview` proposes a fresh numerical policy from caller ceilings
and the local executor's numeric capacity/reservation observation. It performs
no submission or task mutation and separates feasibility from temporary
admission readiness. `numerical_program.plan` and `method_request` retain method-specific resource
estimates and unavailable sizes; the numerical-policy memory ceiling also covers dense preflight.
`dense_reference` and `low_energy` own their representation-specific estimates.
This connection does not choose scientific shape families or forecast runtime.
`matrix_free.compile_local_products` exposes the same finite physical sum
without full-vector addressability. The optional `mps` adapter consumes it
through TeNPy's MPO, two-site DMRG, contractions and native HDF5 persistence.
It owns no second physical compiler, convergence policy or scheduling layer.
ED retains full-vector indexing checks. MPS measurements currently cover
ordered products and physical-chain prefixes; sweep stability is a native
diagnostic. This method API is not yet a numerical-study tool route.

The live `matrix_free`, `low_energy` and `low_energy_run` owners provide the
D action, adaptive solver and original returned-state archive. Monomial action
uses row-contiguous blocks and disjoint row workers within the numerical thread
grant; event pacing and worker counts remain observations, not spectral evidence.
The same compiled local products can materialize a full standard SciPy CSR
matrix. Generic sparse assembly lives in `matrix_free.ProductOperator`, shared
by Hamiltonians, explicit conserved blocks and final observable restrictions.
`low_energy.solve_iterative` retains one adaptive algorithm for both action
representations. The public auto choice uses assembly and native-workspace
estimates, including possible allocator retention and centered actions.
`slepc_solver` binds the standard Hermitian block LOBPCG/GD kernels.
`low_energy` selects default or robust and owns all physical, precision and
coverage checks; no project-owned recovery kernel is executed. `pauli_count` owns complete exact
commuting-reference interval counts with separate numerical subspace joins.
Its optional exact binary-local coordinate recognizer and isolated invariant
block API require complete local identities, reference counting, commutation
and exterior separation. The resulting Clifford coordinates need explicit
operator transport before original-space observables; they do not replace
the ordinary physical archive contract. The [ququart qualification](reports/numerical-invariant-ququart-band-2026-09-11.md)
retains that boundary and an independent full physical-band spectrum.
`numerical_precision` enforces real/complex double array and native boundaries,
including rejection before implicit widening can hide another floating format.
Dense and explicit sparse ED select real double for exact real symmetric
Hamiltonians; matrix-free real states also remain real through the numerical
archive. Historical complex double archives stay readable. The historical
[Hermitian solver audit](reports/ed-hermitian-solver-audit-2026-09-10.md) and
[requested-count qualification](reports/native-hermitian-requested-count-2026-09-10.md)
retain their original solver failures and comparisons. `arpack_solver` and
`primme_solver` are claim-scoped experimental controls; `block_ritz` is
historical source for frozen evidence. None belongs to the live job closure.
The native calling policy is qualified against full small spectra and scoped
larger requests; general ED release remains subject to the common scientific
and receiving checks.
`pauli_reference` supplies an optional complete Clifford-block inverse for
preconditioning; `pauli_block_counts` independently verifies exact threshold
counts in every reference block, using integer congruence and a perturbation
norm bound. Reference eigenvectors only propose verifier coordinates and
iterative acceleration. These owners use the physical tensor compiler and
never own scheduling or target data.
`majorana_reference` recognizes complete cubic Pauli bond graphs and counts
every gauge character with its required physical parity. Verified
single-particle intervals and complete parity order statistics provide finite
physical count bounds without stored many-body reference eigenbases. Its
[local proof](design/majorana-reference-counts.md) owns the domain and
denominator; `ed_bond_qualification` supplies independent full spin oracles
and retained adaptive-solver controls. Counts and physical-state computation
remain separate.
`spectral_window` owns scalar exploration, prefix eligibility and conditional
gap estimates, separating spectral-prefix support from state-subspace accuracy;
`spectral_guard` performs the independent full-complement polynomial probe.
Resolved cuts remain competing interpretations. The recorded probe is empirical,
with no certified floating-point miss probability or general index coverage.
Archive readers replay its scalar decisions without rerunning that kernel;
historical results retain their original producing policy.
Per-prefix state precision uses coverage-limited separation and normalized
residual leakage, independently of spectral-prefix support. The metadata
reader reconstructs those decisions without importing an iterative kernel.
`finite_size` owns conditional interval extrapolation of reopened per-prefix
size series, with explicitly declared geometric coordinates, inverse-power
models, remainder bounds and range checks. It retains missing coverage and all
candidate dimensions, and makes no unconditional bulk-gap or GSD selection.
`spectral_window` adapts complete dense gap estimates. The numerical role
explicitly requests and freezes an assessment with its raw series and declared
scaling assumptions. Completed studies are only read;
new code never retroactively fits or upgrades their original observations.
The claim-scoped `ed_size_controls` and `ed_size_qualification` generate matched
physical families and qualify this method with full occupation-action and
analytic spectra, independent of the ordinary solver's choices.
The [translated open-chain controls](reports/numerical-open-chain-scaling-controls-2026-09-11.md)
also exercise actual dense-to-matrix-free size studies against complete
free-mode spectra and independent state actions, with declared asymptotic
remainders. These qualification utilities remain outside the live solver.
The claim-scoped `ed_qualification` driver generates complete-spectrum and
finite local controls, retains counterexamples and compares policy revisions.
Its `ed_local_controls` fixtures supply spin-1, clock, mixed-dimension and
fermionic inputs with an independent full occupation-action oracle. Explicit
local representations continue to enter through the existing physical contract;
general relation-to-representation construction remains a separate design.
Its campaigns run through C; live solver and consumer modules do not depend
on this development driver. It neither chooses a physical study nor promotes
code automatically.
The shared spectral evidence and size series preserve the per-prefix gap
assessment, including one-sided terminal bounds and unresolved interior
subspaces. They do not convert counted bands into GSD or probe authorization.
The optional
numerical `low_energy` policy chooses dense pilots and partial frames. Bound
compatible complete summaries can inform the initial window, including from
original history; the solver owns subsequent expansion. Optional auxiliary
working columns are allocated independently of accepted returned states and
are included in memory/method checks. C freezes this same study
and retains typed solver progress. `numerical_program.read_result` checks the
original archive bindings and physical/coverage correspondence for both the
study handoff and history without loading arrays or repeating pair checks.
Sparse indexed-reference coverage and matrix-free empirical block stability
remain distinct methods. The live role uses the latter and preserves unresolved
lowest-index coverage. Existing local and EE/ES probes require explicit policy
permission to use an empirically stable partial subspace. The conditional
measurement guide uses the latest attempted frame, without inheriting a
complete pilot's coverage. No new numerical result format or scheduler is added.
The numerical agent may supervise through read-only progress views and separate
authorized job controls; its absence leaves the accepted plan running. The
[intervention boundary](design/numerical-input.md#live-supervision-and-interventions)
keeps control changes, method quality and frozen evidence distinct.
`study_handoff` reopens one original proposal and every attempted run in a
frozen numerical study, checks physical-model correspondence and prepares a
separate target-aware catalogue. It does not run numerical or category kernels.
`comparison_program` reads that catalogue and freezes scoped comparisons plus
a candidate summary using the existing four numerical-assessment axes; it
has no numerical execution or upstream-write capability. A continuation task
gives `lattice_program` the original numerical analysis, separate assessment and
bound predecessor. It can record a research decision without resubmitting an
unchanged model. These joins establish correspondence and integrity, not phase
identification, upstream access isolation or scientific admission.
`study_handoff` also reopens complete category-to-decision episodes and prepares
continue/revise/stop transitions. New numerical tasks withhold supplied target
answers by default. Explicitly selected research uses the existing question and
resource packet; no category, proposal or comparison material is imported
automatically. Its supplier declaration distinguishes general research from
supplied target answers; older undeclared packets retain unknown exposure.
An unchanged model retains complete original numerical history and eligible
states. Supplied or unknown historical exposure needs explicit allowance and
cannot be relabelled blind. No preliminary ED or later disclosure stage is
required. Conditional q can guide a selected request but cannot establish
coverage, a ground space or a gap. Comparison retains separate original-target
and alternative assessments using the same axes. The execution backend and
solver methods keep their separate numerical owners.
`research_loop` is a bounded driver over these public handoffs and the shared
DSH launcher. It can start from an explicitly selected checked candidate via
`prepare_initial_task`, or continue a completed episode. Initial requests are
retained before preparation; only a complete frozen first study/comparison/
feedback join creates round zero. Optional candidate generation uses
`category_handoff.prepare_category_run_task` and the existing lattice proposer.
Alternatively, an existing prepared lattice task enters with its original
interpretation and research resources. `category_handoff.select_category`
resolves either a recorded worker validation or an explicit retained complete
category through the public reader. `study_handoff` and the driver share this
selection boundary; a direct retained source carries no invented worker ledger.
Prepared inputs must bind the same category before any model-provider launch.
Candidate selection is an explicit `respond` choice. `run_candidate_checks`
routes selected model/source bytes through `proposal_check_program` and fresh
lattice feedback, including selected revisions after numerical comparison.
The check reader reopens original inputs, calculations and bound report evidence;
it supplies no generated-checker qualification. The driver reopens each actual result
before launching the next isolated
role and imports prior lattice research through `construction_research`.
It records each completed candidate summary, research decision and pending
stage. An explicit round allocation, stop, required revision/check or incomplete
stage ends the invocation without an automatic retry or phase judgment. New
stops distinguish pause, candidate abandonment and episode completion. Numerical
policy and durable jobs remain separately owned; the driver is not a scheduler
or a scientific DB admission mechanism. An explicitly supplied completed next
study is reopened against the full prepared input before comparison, without a
new numerical launch. The DSH run surface bounds final host exit after terminal
accounting and graceful disposal; it does not terminate compute-side jobs.
The same `study_handoff` owner prepares pre-numerical check feedback from a
retained proposal and independently supplied scoped reports. `lattice_task`
validates their structure and exact subject; `lattice_program` binds responses
and revisions, including optional reuse of unchanged source bytes. Old checks
cannot qualify a changed candidate. The claim-scoped honeycomb checker is a
separate producer, never a dependency of these live owners.
The optional `integrations/dsh/packages/bundle/src/codex-home-auth.ts` supplies
a read-only local login to DSH's existing Codex model transport. It belongs to
host authentication, contributes no agent tools and imports no Codex context.
Account selection and model settings remain local operating choices.
The claim-scoped `reference_study` connects those live consumers to the existing
pointed interpretation, the lattice column action, `dense_reference` using
NumPy's complete eigensolver, and hu's pinned spectrum diagnostics. This
qualifies one concrete handoff; it is not a production numerical owner or a
general proposal framework. Live modules do not import either reference tool.
The claim-scoped `cyclic_double_example` generates explicit order-two/order-three
models and checks a supplied complete N/F/R coordinate/gauge witness. Its
separate integer-group action qualifies the finite transcription. It is a
[construction review sample](design/examples/cyclic-double-proposal-review.md),
not an added live backend, registry or physical-contract extension.

`identity.lattice` owns the shared integer-matrix, complete saturated-kernel and
canonical HNF mathematics. Its untrusted producer first tries exact rightmost
unit elimination in `M^t u=0`. Dividing a whole equation by its integer content
and eliminating a unit preserve its complete integer solution set. Free-coordinate
unit rows give the canonical left-pivot basis. A nonunit residual declines this
method and the original full system goes through standard FLINT row-HNF of
`[M | I]`; zero-first-block rows supply the canonical integer kernel.
The earlier bespoke incremental reducer and its
separate test file are retired; a small independent Smith oracle remains in
the existing identity tests. The complete checker uses explicit sparse
Gauss-Jordan rank, Python annihilation and HNF conditions, and exact saturation
checks, not a repeated native constructor. Independent C7 reconstructs its
own full matrices and minimizer fibre and checks each new support kernel once
at its consumer boundary. Progress reports the actual unit-elimination or
graph-HNF/extraction route and validation
with actual dimensions and return costs, not invented native pivot counts.
Installing python-flint may change SymPy's default dense backend; it must not
silently change this checker's sparse algorithm. Selected small pointed-phase
and rational or Q(sqrt(-3)) support-stratified identities use these Python owners;
Julia/Nemo supplies the other scalar
identity domains. Shared FLINT arithmetic is not itself
algorithmic independence or category validity; the distinct reconstruction and
complete mathematical checks establish the selected assurance. Python's HNF
predicate checks strictly increasing leading pivots, which already imply zeros
below each pivot, and every stored nonzero upper residue. Omitted entries are
zero and satisfy the positive-pivot residue bound. Full row reading, rank,
annihilation and saturation obligations are unchanged; this is not a clipped
matrix or a cached identity. For saturation, a unit-pivot column in a checked
HNF is zero on every other row. Unimodular column subtraction clears its row,
splitting a direct integer summand; removing these rows/columns preserves
saturation. The same exact prime-rank test remains on all nonunit-pivot rows.
Complete identity reads validate each envelope and integer lattice at its
owning boundary. Comparison to an already minted/checked identity compares
all exact bytes, including its digest, without hashing both values again.
Plain integer rows use the standard JSON encoder only after exact-type
selection; mixed values retain the existing exact/Unicode rules. Canonical
bytes, identity addresses, mathematical checks and old-result reads do not
change. This is neither a cache nor a source-version lock.
The native `CanonicalGaugeLattice.jl` uses FLINT's HNF predicate plus explicit
nonzero-row exclusion. Distinct nonzero pivots prove full row rank without a
second rank computation; exponent nullity, annihilation and saturation remain
mandatory. This simplification does not establish a whole-search speedup.

The Python scalar predicates live in `verification.based_ring` and
`verification.scalar`. `check_stages` checks full fusion once, then both
hexagons, retaining each stage's outcome. The same full fusion predicate serves
N/F-only inputs; `check_braiding_after_fusion` serves dependent R only after the
receipt owner binds the complete child N/F to its positive parent. It does not
replay the parent's pentagons. `closed_object` selects this exact Python
arithmetic for complete canonical rational scalar N/F or N/F/R of rank at
most nine, and complete pointed rank at most nine with nonzero 24th-root F/R
values. Complete scalar Q(sqrt(-3)) inputs of rank at most eight also use that
ordinary primary. `exact_algebraic.eisenstein_values` selects their exact
quadratic discriminants and invokes the existing canonical root decoder and
`Field`; it adds no second number-field backend. Every selected input still
receives all mathematical predicates. The S3-double SP2 now uses the same
existing exact field with the qualified integer-kernel method. Every support
stratum and automorphism remains. Orbit minimization compares all varying
canonical JSON fields in their original key order, encoding each complete
basis once per support and the whole winning signature once; complete native
comparisons preserve the original identity bytes. The earlier graph-HNF-only
experiment remains unqualified, not erased by the later successful method.
For rational and quadratic SP2 characters, equal exact coordinates are
interned once into integer symbols. Integer exponents are combined, including
cancellation, before exact multiplication; repeated powers are reused only
within that computation. Zero support is still explicit and every coordinate
and automorphism remains. Integer-matrix normalization keeps full type, shape,
copy and subclass behavior while avoiding redundant ordinary-int conversions;
rank, annihilation, saturation and HNF checks are unchanged. Neither operation
is a reusable proof, a persisted cache or a wider arithmetic domain.
The existing `backends.exact_algebraic.phase_values_24` owns the finite exact
table shared with identity; it selects arithmetic, not category validity.
Separately, construction's `backends.algebraic_products` multiplies exact
phases of order dividing 48 by cyclic exponents, with integer-ordered
cyclotomic literals. Complete 48-by-48 native comparison and two full rank-six
verification/identity/C6/receiving consumers qualify this arithmetic cutover.
It does not widen the primary verifier's domain; nonphase algebraic inputs
retain QQBar, and completed records retain their recorded source references.
Other ranks, coefficient domains and noncanonical/incomplete inputs retain
the native route, not a negative verdict. Modern inputs use the complete
scalar contract and direct exact values, never the legacy expression
parser. Legacy modular, identity and qualification consumers use the same
owners without wrappers. The modular projection is independent of Julia,
not of this Python primary; selected native C6 supplies separate qualification.

The claim-scoped bounded-cohort runner directly executes its ordered search
and atomic identity phases. Ordinary dependency substitution belongs in tests,
not parallel production/test methods or private capability tokens. The complete
validity archive is reopened once before identity. The newly persisted result
is checked against those same frozen validity bytes; later public reads
independently reopen the complete archive and scientific joins.

`backends.exact_runtime` owns the v1 runtime body for current and claim-scoped
consumers. The duplicate flat runtime owner is removed without a forwarding
module. Independent C7 also uses this owner directly, with its explicit
`cr1_independent_c7_process` context and unchanged v3 envelope. Only a reader
explicitly selecting that context accepts v3; default v1 scope remains
unchanged. Both use the complete common body checks. The old C7 overlay,
surrogate observation and separate runtime test are retired; the independently
implemented C7 mathematics and native-only requirement remain separate.
Selected Python primary and dependent-R executions observe actual CPython,
SymPy/FLINT, platform and thread environment without probing Julia or requiring
its installation. The existing v1 body uses null for unused native fields;
that branch is confined to the primary and standalone dependent-R contexts
without an operational timeout,
not accepted as C6/C7 or native solver evidence. Backend selection still comes
from the complete arithmetic input, never a missing-runtime fallback or a
constructor family name. Fresh native observations retain their pinned runtime
checks; original mixed Python/native bodies remain readable. Recorded validation
checks the observation's content identity and internal version agreement,
without opening today's Project/Manifest or observing today's Python.
The enclosing reader still checks the recorded artifact reference, source
closure and scientific receipt/kernel joins. Provenance alone grants neither
a mathematical verdict nor fresh-execution/attempt-resume authority. Current
pin equality remains a fresh-runtime check, not a completed-DB requirement.
The native probe and unselected closed-object inputs use the existing Julia
process boundary; frozen transient inputs use its existing staging mechanism.
Optional package-only images follow the existing manifest/runtime resolver,
with plain-Julia fallback. Project mathematical source is loaded from the
frozen closure. This is startup amortization, not a persistent service,
cached runtime observation or reused mathematical verdict.
The persistent verifier observes once and separately binds its primary and
dependent-R contexts to that same body. Both context records and the worker's
actual runtime checks remain; rebinding is not another probe or independence
evidence. No observation is cached across executions. Historical v2/v3 context
envelopes keep their distinct claims while consuming this common body owner.
The shared batch validator checks the actual one-shot or persistent result
format selected by its caller. It does not rewrite persistent diagnostics into
a one-shot envelope. Complete item/parent bindings and C1/C4/C5 accounting are
shared; one-shot protocol poisoning yields only implementation failures, while
a persistent protocol violation poisons its worker before any batch result is
sealed. This changes no native format or mathematical predicate.
The claim-scoped `verification.local_batch` owner supplies standalone dependent-R,
one-shot batch and persistent execution. It shares source scanning, public
`validate_fusion_parent`, complete request transport and ordinary receipt
assembly; the former flat batch/worker/child owners are removed. Selected complete
Python N/F and R-only batches return ordinary per-object receipts, never a
fabricated native batch envelope or launch counter. The whole input is selected
before execution; mixed/unselected batches retain the native route. A Python
implementation failure returns no partial batch. Exact parent matching includes
ordered labels, unit, all stored N coordinates and complete decoded F. Native
standalone inputs keep their fresh-process protocol; explicit persistent
campaigns keep their native runtime and request accounting. The receipt owner collects all referenced
evidence and checks complete-byte collisions; primary readers and dependent
parents consume it without a second artifact store. Its stage location does
not promote the archive interfaces into the live search API. C1 reuse is confined to one exact N domain
inside a batch; C4/C5 still check every eligible complete presentation, and
neither process reuse nor recorded replay is independent C6/C7 evidence.
The general equation producers use the existing internal already-paced hint
only after their own timed interval elapses. The serializer does not apply a
second backoff to those events; untimed observations retain adaptive pacing.
The hint has no serialized field, mathematical or recovery authority.
Bounded cohort and rank-four recovery call their existing owners directly,
without captured callable aliases or function/default/closure self-sealing.
The implementation is trusted code; proposal data and retained inputs are
not. Public runs do not accept injected verifiers or publication callbacks.
Exact cohort configuration, source/runtime/input bindings, complete ring
closure, deep reopening, fresh C4/C5 and final identity checks remain. This
removes an in-process pseudo-integrity layer, not a scientific predicate or a
resume invalidation rule. Completed databases remain outside recovery.
The attempt owner also uses the single existing persistent-proposer type
directly. Post-archive R-emptiness candidates use ordinary retained bytes and
the existing `build_empty_solution_domain_input` / `resolve_empty_solution_domain_input`
and exact C8 verifier. There is no additional candidate-archive registry or
process-local coverage handle. The complete producer batch remains immutable;
zero output alone is not emptiness, and exact parent, request, quantifier,
witness and terminal-domain checks remain at their scientific owners.
Dependent-R receipt and artifact assembly belongs to the existing
`BraidedChildExecution.from_validated_kernel` owner. Standalone, one-shot batch
and persistent consumers pass their already checked kernels directly to it;
the duplicate batch assembler is removed, without a forwarding function.
Each consumer retains its own implementation snapshot, runtime context,
process/route flags and kernel validation. Shared assembly preserves complete
parent bytes, checks every referenced payload and rejects evidence collisions;
it supplies neither a fusion replay nor independent mathematical evidence.

The lattice package owns geometry/support expansion, local operator action,
graded assembly, and a derived readable view under the
[v2 contract](design/lattice-model-contract-draft.md). It uses no theory
private helpers and implements no ED/DMRG solver. Numerical consumers own their
representations, basis transformations, checks, and observations; proposal and
verification own physical assessment. The
[first executable release guide](design/lattice-model-v2-release.md) identifies
the current grammar, public entry, compatibility and consumer obligations.
Historical v1 remains a structural validator; the named candidate predecessor
shares the physical interpreter while retaining its input version. No live
module imports the historical flat validator.
The separate claim-scoped `lattice.hu_worker_conformance` probe consumes a
pinned external test worker for complete small-Hamiltonian comparisons; no
live module depends on that probe or on a numerical contributor's checkout.
The claim-scoped `lattice.target_handoff_example` exporter consumes public
retained-category readers and the public lattice interpreter to produce one
reviewable target/proposal/request example. It owns no theory verifier,
general TQFT profile, solver or live admission path.

The retained finite-symmetry entrypoint is
`autotqft.evidence.finite_symmetry.run_real`; its public read path is
`reopen`. It accepts a method-labelled parameter candidate, completes exact
`N/F/R`, requires a positive verifier result, computes identity, writes the
compact category artifacts to staging, validates them, and publishes the
directory atomically. The optional `verification_output_directory` saves the
same typed verification execution, including actual source/runtime inputs,
through `closed_object.persist_closed_execution` in a separate fresh root.
It never repeats verification. If identity later fails, that completed proof
retains validity-only scope; it is not a successful category-search terminal.
Default compact results are unchanged. There is no partial-result resume path.
This entrypoint is currently scalar and braided. New v3 results retain all
bytes in the existing proposal artifact inventory: the named input/request/
bundle/spec files plus content-addressed stratum, ruleset, construction and
origin files. One recorded-proposal validator serves generation and reopening.
There is one outer completion call per run and none on v3 reopen. Fresh small-
family constructors run their complete formula/structural checks once;
supplied construction documents still undergo reconstruction and validation.
Reopen checks recorded provenance, complete subject, positive receipt and
identity bindings; it does not execute the recorded code or establish a fresh
or independent algebraic proof. The v3 schema reuses v2's scientific body;
its version and content-ID domain distinguish the mandatory artifact storage.
Missing v3 artifacts are an error, never an automatic reconstruction fallback.

Historical v2 results retain their original source-reconstruction check because
they did not save all those bytes. They and their schema are not rewritten.
That check may require the exact producing checkout: constructor/ruleset
hashes in a frozen v2 trial need not match current code even when every N/F/R
byte agrees. Preserve original historical replay separately from fresh
complete-category reproduction; neither is a new model observation. Retained
references use the actual record's version. This is not a blanket invalidation rule for
completed databases. Scalar and matrix identity profiles are not interchangeable.

The complete supplied near-group matrix entrypoint is
`autotqft.evidence.cyclic_near_group.run` (and `retain_completed`/`reopen`/
`inspect_retained_result`). Its completion owner
runs the existing full source/Cuntz constructor, its verification is the shared
closed-object owner, and its Python identity owner enumerates the finite
source-automorphism orbit. The existing method-labelled source, complete spec,
generation receipt and full verification directory precede `IDENTITY.json`.
`retain_completed` instead consumes complete generation/spec/source bytes and
a matching positive closed proof, copies their validated bytes into a fresh
result, and uses the same root-last identity writer. It never reconstructs
missing components or executes algebra. There is no new version envelope or
partial resume. Reopen checks every recorded
join and the whole permutation orbit without algebra or today's source pins.
The input must already be a complete exact source proposal; proposing b and
allocating model work remain upstream. F-only and source-scope restrictions
are explicit, not a second scalar SP2 or general GL implementation.
The inspector returns original source/spec/generation bytes, the positive
receipt and explicit complete N/F metadata and basis conventions. A cheap
`verification.cyclic_near_group.check_cyclic_fusion_structure` checks every N
coefficient against supplied finite-abelian coordinates before labeling the group as
`invertible_objects`; it does not put the noninvertible object in that group.
This is a theory read interface, not automatic matrix input acceptance by the
scalar lattice-proposal consumer. No metric, grading, tensor action or physical
symmetry is inferred.

The explicit noncyclic input supplies canonical invariant factors and the
complete exact bicharacter in `abelian-near-group-exact-invariants@v1-candidate`.
It is disjoint from the unchanged cyclic input contract, not a reinterpretation
of completed cyclic data. The same source validator, coefficient transport,
Cuntz word algebra, F compiler and public retained-result owner serve both.
Group coordinates vary fastest in the first factor. The rho-unitary reduction
checks every coordinate generator, all its phase recurrences and the identity
element; it does not assume a noncyclic group has one generator. Python enumerates
automorphisms by complete generator images and bijectivity, without factorial
label search. Source-orbit identity is still conditional on the complete
source/construction/positive-proof join, not unrestricted GL identity or census.
An explicit source can honestly declare literature exposure without affecting
its equations; such a source is not a blind proposal observation. Cyclic source
firewall declarations and all historical schemas retain their meaning.

The constructor driver and its three historically named cyclic Cuntz/invariant/target modules are
now explicitly owned native dependencies. Their source/complete-output controls
qualify this consumer, not every other function or family. The old Julia orbit
function remains the selected differential reference; ordinary cyclic identity
no longer starts Julia or repeats source equations.

The Z5-specific verifier, verification/equivalence envelopes and their readers
are retired, along with the native compilation-replay launcher. Their completed
envelopes remain readable at preserved source; there is no replacement reader
or migration of completed data. Ordinary retained parents use the shared
closed-object owner, which joins the recorded positive receipt to its actual
complete kernel without native replay or current-source locks. The public
cyclic result supplies new complete parents to the general C7 and selected-
partition owners. Fresh matrix pairs go directly from the general executor
through the existing handoff and archive owner. The fixed historical partition
registry remains unchanged and its complete archives still reopen. That owner
explicitly accepts `subject_schemas=("spec@v3",)` for modern matrix
parents, or the two existing subject schemas for a mixed historical/modern
pair. The selected profile set must also be supplied on reopening; profiles
are never inferred from payload shape or silently added to the old registry.
The same owner accepts an explicitly selected cyclic theorem partition after
fresh complete source/parent/metric checks. Its pair assurance names the theorem,
not matrix C7. It adds no second archive format or identity framework.
Recorded implementation validation and complete receipt/component/kernel
resolution belong to the shared closed-object owner, replacing the duplicate
archive implementation validator. They read recorded bytes, not today's code.
Scalar and matrix C7 share complete result assembly in the existing pair
executor and use `autotqft.verification.receipt.ReceiptEvidence`. Their
native decisions, outcome mappings, proposition/route profiles and source
snapshots remain separate. The duplicate pair container and matrix assembler
are removed. Shared evidence has no pair authority: the matrix handoff still
checks the exact pair profile, full parent/family membership and recorded
kernel before scientific use. No live owner depends on this claim-scoped code.
Generic pair scheduling belongs to the existing category-v2 selected-partition
owner. Its old fresh evidence/membership producers and separate scalar SP2
wrapper are retired. Historical evidence/membership validation remains;
ordinary scalar identity uses the complete-object identity owner, not the
old candidate-envelope chain. Matrix pairs, selected partitions and their
recorded proof joins keep their existing owners and scientific semantics.
The preserved historical reader requires complete positive-root coverage of
its frozen inventory. Current selected scopes instead bind all declared
complete parents directly; they do not claim coverage of that old inventory.
The separate Z5 planner and its forwarding/projection helpers are removed. Planning
preserves canonical anchors, full-graph consistency and exact terminal proof
requirements; it does not infer distinctness from a missing pair or run C7.
The existing matrix executor's `replay_proved_pair` owns fresh native
certificate replay and the complete recorded-receipt checks. The separate
Python adapter and its standalone execution controls retire. The handoff first
resolves complete positive parents, then supplies immutable pair/subject/result
bytes; the executor checks their common proposition before creating private
native inputs. No intermediate observation class, mutable caller-file lifecycle
or serialized-verdict-to-terminal API remains. The native standalone oracle
still checks complete parents; proved-parent replay skips only C1--C5 while
checking every C7 obligation. The common source-blind environment and native
internal progress remain. Historical readers grant no fresh-execution authority.
Independent ring-map exhaustion and engine-free unit-ideal replay are unchanged;
their shared categorical compiler does not establish implementation independence.
No new pair schema, archive framework or default C7 mathematics is introduced;
this bounded consolidation does not complete whole-repository contraction.

The live exact Julia closure is intentionally narrow:

- `prototype/jl/scientific_local_verification_driver.jl` with `src/Verify.jl` and
  `src/CoefficientFields.jl` retains the general fusion/braided and matrix
  kernel used by the shared closed-object owner. Its selected `scalar` mode
  uses `src/SpecIO.jl` and `src/ClosedScalar.jl` with the same result/error
  protocol; the duplicate scalar driver is removed. Type-specializing this
  mode avoids compiling unused matrix/coefficient branches. This ownership
  does not qualify every legacy refinement function;
- `prototype/jl/scalar_identity_driver.jl` with `src/ScalarIdentity.jl` owns
  exact scalar SP2 computation for explicit complete F-only and braided
  profiles, including ordered same-N batches without solver loading;
- `prototype/jl/scalar_independent_c6_driver.jl` with
  `src/AtlasFIndependent.jl` and `src/AtlasRIndependent.jl` owns the selected
  separate exact C6 replay used to qualify a closed scalar presentation.
  Within one batch it checks each byte-identical complete N/F transport once,
  keeps every original F/R occurrence and checks every R after its positive
  exact parent. Actual execution counts distinguish this from the historical
  per-occurrence kernels, which remain readable. No state persists across calls;
- `src/Exact.jl`, `src/CanonicalIdentity.jl`,
  `src/IdentityDomainRegistry.jl`, and `src/CanonicalGaugeLattice.jl` are the
  shared exact identity substrate; and
- `scientific_exact_verifier_progress.jl` and
  `exact_runtime_probe.jl` expose verdict-inert progress/runtime observations.

`ClosedScalar.jl` is the scalar mathematics used by `Verify.jl`; there
are no longer two native primary implementations of the based-ring, scalar F
and scalar R predicates. Python and native routes retain their explicit
arithmetic domains. Qualified Python-selected public execution skips unused
Julia probes and native installation, recording only the actual runtime.
Unselected domains and explicit identity deadlines retain native execution.
The general consumer retains legacy input handling and
exactly matched within-batch N reuse; neither bypasses that N check. The shared
F extension preserves completeness, rigidity and associator invertibility.
Its pentagon loop uses ordered fusion-support projections and omits only
provably zero summands. Every original equation row remains accounted for,
including structural zero rows, with unchanged failure order and progress
totals. The progress denominator is factorized to cubic work. Independent
Atlas F/R replay remains separate, rather than becoming a second invocation
of this primary implementation.

The general native entry has four CLI modes: `single`, `child`, `batch` and
`campaign`. They share complete primary or parent-dependent verification,
not validity across inputs. A batch may reuse exact N checks; a campaign
reuses only the process across batches. Fresh children retain early indexing
rejection and role-tagged parent/child loading, consume the actual positive
F receipt, and check all R/nondegeneracy/hexagon obligations without C1/C4
replay. Typed input failures remain item-scoped; unexpected shared-backend
exceptions poison the worker. Fresh-process error mapping remains separate.
The pure scalar fast entry is unchanged. Top-level mode selection and one
local specialization hint limit cold compilation of the shared adapter;
there is no new supervisor, schema, unchecked path or compatibility driver.

Bounded Python work uses the causal attempt and whole-ring recovery owners.
The redundant Python ring scheduler, process-tree watchdog and automatic
ingestion loop are retired, with no forwarding CLI. The claim-scoped native
`ring_runner.jl` remains for its complete R1/Vec(Z2), C8/quotient and NOCAT
consumers. Native NOCAT controls build their two exact requests through the
existing completion contract and invoke that same computation directly.
Existing output is not a request identity; completed-evidence reads and local
whole-ring recovery retain their distinct boundaries. No mathematical kernel,
historical result or DB writer is replaced or activated by this retirement.

`SpecIO.jl` is the single native byte/value boundary for both kernels: duplicate-
key-rejecting JSON, exact-root decoding, scalar envelopes, canonical proposal
writers and finite progress callbacks. It replaces `ScalarSpec.jl` and the
copies in `Verify.jl`/`Solve.jl`, without a predecessor wrapper. General/legacy
interpretation and every mathematical predicate remain in `Verify.jl`;
completeness is not inferred by the codec. Bound matrix-pair result bytes use
the same public parser, not its private dictionary implementation.

Cyclic source artifacts, survivor compilation and source-orbit consumers load
the verifier/codec rather than `Solve.jl` just to decode or serialize values.
Python still owns control and retained evidence; Julia retains exact values
and qualified kernels. This is not removal of all solver dependencies:
matrix GL equivalence actually solves equations, and `Spine.jl` still uses
solver-owned pentagon-coordinate enumeration. Their remaining ownership must
be reviewed through those complete consumers, not hidden by thin wrappers.

The verifier executes a frozen source snapshot whose component references are
bound into its receipt. Python independently checks the identity result's
complete coordinate domain, canonical gauge lattice, and SP2 envelope binding.
It does not independently reevaluate every exact invariant value. Binding the
identity implementation/evaluator and any claim-required independent C7 replay
remain release-review items, not hidden current authority.

The former Atlas admitted-context and receipt-backed scalar-identity adapters
are retired consumers, not parallel identity APIs. Current complete-scalar
identity uses the direct owner above. The Atlas-R proposition-resolution
adapter and dedicated Julia launcher are also retired: the archive-qualified
category survivor now shares the live owner's complete braided SP2 checker,
character-matrix and canonical-lattice checks. The historical reader checks
its original schema, upstream-receipt assertion and logical coordinate counts,
then projects into that shared mathematical check without changing stored bytes.
Character coordinates join the four exact nonzero fusion supports and restore
the declared coordinate order; zero F values and noncommutative N remain covered.
Based-ring and character-construction progress begins before the actual work.
This does not rerun category algebra or add a second
identity framework. The Atlas-F wrapper and standalone Julia launcher are
also retired. `identity.complete_scalar.compute_complete_scalar_fusion_identity`
accepts canonical complete N/F bytes after an upstream exact PROVED result for
those same bytes. It returns the existing F-level SP2 identity directly; it
does not invent braiding or duplicate the validity replay. Noncommutative
multiplicity-free rings and zero F support remain in scope. Python checks the
full based ring, support-restricted saturated lattice and envelope; Python or
the native owner evaluates exact orbit invariants according to the qualified
coefficient/rank profile below. Independent C7 and reusable
normalized-context mathematics remain claim-scoped for distinct propositions.
The complete-scalar owner also exposes one ordered complete-byte batch entry.
Qualified inputs execute in Python; all unselected inputs share its existing
native driver and transport. Grouping includes exact source labels, order,
unit and full N, not just a canonical ring ID. An explicit identity deadline
selects one interruptible native batch, with nonfinite budgets rejected before
computation. The separate survivor-native transport, transient batch artifact,
two sealed handle types and unused singleton producer are retired. No new
persisted schema or compatibility wrapper replaces them.
`ScalarIdentity.braided_orbit_batch` compares every
presentation's complete N, constructs one internal orbit context per group,
and evaluates every occurrence, including repeated identities. No caller-
supplied context, persistent cache or partial result prefix is accepted.
The native orbit minimum carries the rank of its winning saturated basis
alongside the complete serialized signature, including zero-support cases.
It does not decode that internally generated signature merely to count rows.
Complete Python lattice/envelope checks and independent C7 remain separate.
The native IPC and persisted per-occurrence formats remain unchanged. Transport
checks full order/topology, and the shared identity owner checks every entire
kernel once before returning the ordered list. The archive adapter first reopens
all positive F/dependent-R inputs, then builds every original occurrence record
with one producing-source snapshot. The cohort checks full occurrence order
and its archive joins without a second replay of unchanged kernels. A late
kernel failure returns no successful prefix. The completed-record reader still
performs its own complete envelope, lineage, lattice and scope checks without
reading current source or running C4/C5/native identity. This reader does not
independently reevaluate invariant values. There is no new receipt or proof cache.
Old candidate registry/runtime JSON retains its original source
bindings for frozen replay; those descriptors are not current dispatch tables.

The claim-scoped family-partition proposer uses one
`scientific_scalar_quotient_candidate_driver.jl` for the existing F and F/R
contracts. Python still owns covered-input resolution and archival handoff;
the native entrypoint uses the existing exact `GaugeClasses` classifier and
preserves every membership edge. Its output has no verdict or identity
authority. The two quotient propositions share the claim-selected
`identity.scalar_quotient` owner. C8 similarly uses one claim-selected
`verification.scalar_coverage` owner with fixed `FUSION` and `BRAIDING`
profiles, not a plugin registry or a new live-search dependency. It shares
candidate byte/reference checks, exact-runtime staging and receipt machinery;
complete F coverage, positive per-F R coverage and exact empty R keep separate
premises and executors. Both a direct empty-certificate query and an archived
empty-domain result remain supported. Candidate/kernel schemas and scientific
ID rules are unchanged, and completed results read without current source.
The replaced flat F/R owners and compatibility imports are removed. C8 uses one native
`scientific_scalar_coverage_driver.jl` with explicit `fusion` or `braiding`
selection: F main-slice/atlas coverage and fixed-parent R count/emptiness
retain separate mathematical checks and their existing output contracts.
The Python consumers share frozen-byte staging and command construction in
the existing `backends/julia_process.py`; this transient tree is not evidence
or resume state. One R candidate writer emits the unchanged byte contract
with an explicit boolean empty-locus selection. Its distinct nonempty-family
and empty-domain executors remain; an empty proposal list alone cannot select
or prove emptiness. The duplicate empty-candidate producer is removed without
a compatibility wrapper, new schema or historical-artifact changes.
F/R coverage, both global-quotient consumers and R-domain accounting now share
the live receipt owner's `ReceiptEvidence` byte container and component
references, plus the existing verification environment firewall. The five
former container classes and their duplicate collision collectors are removed.
The container has no scientific authority: each consumer still checks its
precise receipt proposition, subject, positive parents and full evidence
bindings. `recorded_kernel` joins the one selected recorded kernel's exact
bytes and outcome to the receipt; the consumer then applies its existing
profile-specific kernel validator. This closes a hash-consistent contradictory
receipt/kernel gap without rerunning algebra or requiring current-source bytes.
F coverage, per-parent R coverage/emptiness, the two equivalence quotients and
terminal accounting retain separate mathematical owners and unchanged formats.
Supplied-parent families and nonempty/empty declared-domain inputs share
`solver_verifier_solution_domain.py`. The separate family and empty-domain
owners are retired; all three historical schemas remain. Exact input loading,
references and schema definitions are shared, while the three validators
retain their distinct scientific predicates. Resolvers check the whole input
once and hand on checked bytes with detached public views, not process tokens
or repeated schema replays on every property access. A copied value has no
additional authority. Empty validation requires exact zero-proposal history,
the positive F parent and a separate emptiness candidate. Nonempty coverage
requires every disposition and exactly its positive family; a supplied family
alone proves neither exhaustion nor any pair equivalence. Scalar/matrix C7,
C8, quotient and historical-read consumers use this owner directly.
Python continues to require every applicable positive object receipt; the
native cover does not repeat object validity. Singleton SP2 identities are
not a family quotient or a reason to remove independent membership/refinement
mathematics. This consolidation
does not put claim-scoped GaugeClasses into the live scalar identity closure.
Before a known-long family-proposal campaign, thread the existing GaugeClasses
progress callbacks through this proposal entrypoint. The separate C7 replay
path already exposes them; the current proposer does not. Small-family output
qualification is not a large-family observability or performance qualification.

The inactive based-ring release/package envelope API is also retired. Exact
based-ring validity, canonicalization, complete automorphism context and
independent SAT/LRAT replay remain in their existing mathematical owners; the
active identity path stays in the Python spine. The historical package schema
and source-bound JSON remain frozen records, not an activated release API.
No replacement package framework or Julia launch wrapper is introduced.

Within scalar SP2, the complete ring search returns its whole canonical
automorphism action by conjugating the already-computed source group. The
same-operation orbit context carries that action, the canonical ring identity
and the F gauge matrix; F/R minting and joint-matrix construction reuse them.
There is no cross-task cache or caller-supplied group shortcut. Independent
backtracking remains in the canonical-layout test rather than the live kernel.
Returned identities retain separate mutable documents and unchanged bytes.

The Python SAT certificate consumer calls the qualified watched DRUP checker
directly for its two complete challenges. Obsolete compatibility/candidate
switch wrappers and function-object locks are removed. Mathematical CNF,
lex-minimum and minimizer checks still precede proof replay; naive and Julia
independent controls remain in the existing SAT suite. Historical proof bytes
are read as evidence, not made dependent on current qualification identifiers.

The old Python route/admission prototype is retired too. Its five pure
automorphism-normalization definitions remain as an independent oracle in
the existing LRAT test; the native normalization/context kernels, both exact
N validators and current N artifact consumer are unchanged. Original
proposal-only envelopes retain their producing-source interpretation. The
115-ring full before/after qualification does not activate admission or
identify a ring with a complete category.

The claim-scoped frozen rank-one/two, rank-three and rank-four cohorts use one
`BoundedCohortRunner` in
`prototype/causal_discovery_bounded_multi_n_runner_core.py`. The two existing
immutable rank3/rank4 manifests and all three data schemas remain distinct;
complete released-N readers share this executor, without duplicate manifest
generators or a rank-two private execution dependency.
All three synthetic cohorts use one shared control suite, including the deep
rank-two persisted Python SP2/HNF checks. The separate rank-two test and obsolete
same-implementation differential are removed; the rank-three/four manifest
controls and distinct stored topology formats remain.
Complete ordered F/R accounting,
archive reopening and atomic occurrence-preserving SP2 share one executor
with the original low-rank and two-manifest controls. Search, topology and
identity-batch bodies are methods of that executor, without a second generic
phase layer or error hierarchy. The closed rank-two singleton/batch experiment
driver and its private development-only seam are retired; the real singleton
identity API and archive/batch/cohort controls remain. The captured production routes and separate
nonproduction test seams remain checked. Conservative whole-ring recovery and
the direct rank-four A1 scientific control consume this same N-only cohort
owner. The A1 control composes the general constructor, existing full-subcategory
closure and restriction, complete primary/independent target-N fibres,
closed-object verifier, independent C6 and complete scalar identity directly.
The obsolete target-subcategory proposal/output-replay layer is retired;
its only scientific consumer now composes these existing owners in the R4
control. The public restriction primitive can transport every N/F/R index and
unit along an exact simple-label bijection, without proving target equivalence
or validity by itself. No ring-specific production wrapper or proposal-archive
reconstructor remains. Its historical experimental closures retain their
producing revision, not a current replay API. There are no rank-specific
runner/manifest wrappers, new scheduler, or new resume format. Completed-result
reads validate recorded provenance, canonical unique source paths, full archives,
the result/freeze implementation join and Python identity evidence. They do not
require historical source files to match today's code or rerun native algebra.
The same result owner directly produces the complete ordered scientific view;
the separate projection module and its extra source-binding branch are retired.
All validity, parent, archive and identity occurrences remain in the view.
Only the implementation-bound validity artifact reference is replaced by its
complete scientific content, as before. The view owns a detached exact copy,
rejects absent fields and grants no validity or coverage authority. Original
records keep their old implementation metadata; reads do not remint it.

The old first-positive post-freeze identity envelope and its private callback
are retired after whole-consumer qualification. The bounded cohort owns
its exact archive-binding projection directly; complete single/batch SP2
remains in the identity owner. Arbitrary supplied-N first-positive search
retains its distinct stopping semantics. It is not replaced by full-cohort
enumeration, and original outer records remain at their producing source.
Reexecuting an old producer still needs its producing source; read validation is
not such a reexecution, fresh qualification or resume. Fresh immediate validation
keeps its live-call boundary and result/freeze joins without rehashing current
code already identified by the producer. No completed result is
rewritten to acquire new provenance. Implementation-file cardinality is not a
scientific schema invariant. Validators do not mutate
executor state. No native mathematical kernel moved in this cut.

The old five-mode C4 candidate profiler is retired from the executable tree.
Its slice/strata/basis/bridge experiment orchestration is not a current
scientific stage. General bounded membership, gauge construction, exact unit
normalization, proof emission and independent witness replay remain in their
existing Solve/Presolve/Toric/Witness owners. Historical profile JSON stays
diagnostic; separately emitted witnesses still undergo ordinary exact replay.
The old producer remains available at its Git revision, without a replacement
launcher or current-code requirement on completed proofs.

The remaining diagnostic-only C4 prefix ladder and incidence/variable-order
survey are also retired, including their exclusive helpers, controls and tests.
They measured selected subideals or presentation shapes, never complete
category results. General exact strategies, complete residual systems,
statistics-only stopping, certificate replay and internal Singular progress
stay in the same owners; no replacement profiling framework is introduced.

The claim-scoped localized solver has opt-in quotient-unit normalization
inside `Solve.jl`/`Toric.jl`, with separate reconstruction in `Witness.jl`.
It infers units only from the complete QQ ideal after the inverse equations
are adjoined. Dividing by these units preserves the ideal and its scheme
multiplicity, not merely its zero set. Derived units never become assumptions
of the earlier presolve. One unit-closure implementation per mathematical
owner serves both explicit modes: the historical binomial mode and the
polynomial mode, where one invertible monomial equals a polynomial with a
common coordinate factor. The existing witness context distinguishes these
mathematical choices; no artifact schema or default changes. This is not a
new solver or resume mechanism. The existing localized-first proposer now
uses these full-ideal unit facts with `Presolve`'s reversible sparse pivots,
transports every nonzero condition, and repeats only while the retained
coordinate count decreases. Reverse-order restoration follows every accepted
round after exact extraction. This is an internal solver change, not another
normalization profile. Original presentation/trace ownership remains at the
certification boundary; a compressed generator index is never reinterpreted
as an original witness-core index. Completeness uses the same proposed
contracting loop but earns witnessed trust only through independent replay:
`Witness` rebuilds N, the original trace and all M1 conditions, then derives
each round's units from its complete predecessor ideal, checks every pivot,
and reconstructs all inverse equations. Optional `quotient_reductions` in
the existing witness context store only sparse substitutions and kept indices;
they do not supply trusted generators or unit assumptions. The final complete
ideal is checked against its GB in both directions, including a cofactor row
for every basis element, Buchberger and the standard-monomial/trace-form count.
Small-system dimension alone never supplies that proof. Valid old witnesses without
these reductions retain their original proof boundary and successful check
fields; completed evidence is not rebound to current source. The independent
trace implementation serves both the original and subsequent boundaries,
while emission can reuse the already computed basis. One-term powers use coefficient powers
and checked exponent multiplication, without changing the polynomial result.
Witness deduplication uses a complete exact string key to avoid term-count-
dependent Tuple compilation, without changing persisted polynomial content.

`autotqft.completion.contract` owns requests, proposal/origin identities and
batch materialization for symmetry construction and bounded enumeration.
The four existing query kinds keep their distinct quantifiers; untrusted
coverage, emptiness and quotient candidates retain query/outcome/accounting
guards and exact byte closure. The flat execution-contract reader routes old
request/bundle documents to this owner. The adapter no longer has its own
batch class or materializer.
The scalar adapter shares N-only F preparation and proved-parent R preparation,
with an explicit Boolean choice for the predeclared finite domain. Ordinary
F existence, per-F partial R completion, full F atlas and per-F R enumeration
retain separate query/route/equivalence bindings. One native process boundary
handles ordinary returns and all atlas witness bytes; launch observation and
failure cleanup remain at that boundary. Direct, persistent, coverage and
quotient callers use the existing public source-blind environment owner.
No new execution framework, schema or completed-evidence source lock follows.
The same completion owner reads both original proposal-accounting formats.
Request binding, sorted proposal/origin ownership and certificate query scope
are shared. V1 keeps opaque materialization/raw-count flags; v2 separately
checks every declared invocation, complete origin assignment, unique final
nonreturn boundary and explicit raw-candidate state. Normalization does not
upgrade either format's authority. The separate v2 owner is retired; archive
and replay consumers use this existing public boundary. Original wire bytes,
identities and the v1-only materialized-batch contract do not change.
No new schema, attempted-state reuse or scientific authority follows; affected
qualification is recorded in [status](../STATUS.md#current-code-state).
The closed-artifact graph owner also owns its root-last persistence; the
separate archive source and exclusive test are retired. Filesystem writes and
directory synchronization reuse the existing evidence primitives. One write
transaction resolves the complete incoming graph once, then checks every
persisted payload and root against those exact bytes, including before and
after root publication. These exact comparisons do not repeat identical
profile/dependency extraction. Every later public load still freshly reads
and resolves the full graph. There is no persistent validation cache or
current-source lock. Archive/quarantine results retain their full schemas,
exact integer counts, collision handling and unchanged wire bytes; the shared
schema-definition cache does not store validity. Complete interruption and
pre/post-root corruption controls remain. The measured whole F/R consumer
cost is unchanged; this is not a solver-performance claim.

`autotqft.verification.receipt` owns the seven existing typed receipt builders
and their shared role/scope, parent, plan and trace checks. There is no public
arbitrary-role builder. Its ordinary `validate`/reader remains primary-only;
the historical execution-document reader uses the separate scoped validator
and preserves its existing exception boundary. Exact references use the
existing evidence owner, and hash-consistent adversarial minting belongs to
the existing contract test module. Fresh execution binds the actual shared
source closure; retained completed receipts do not require current source bytes.
The same owner holds immutable receipt/artifact bytes for primary, dependent
and claim-scoped consumers. Construction checks the selected receipt scope;
property reads decode detached values without rehashing or schema replay.
Primary and dependent kernel assemblers retain their stricter role and complete
mathematical obligations. Shared storage is neither an authority token nor
attempt-resume state; it does not change completed DB contracts.

`autotqft.evidence.exact_json` owns exact JSON and the existing domain-separated
identity protocol for live and historical Python consumers. The duplicate flat
identity module is removed, without a compatibility wrapper. Recursive and
streamed encoding retain the same bytes; deep acyclic shared containers remain
valid, cycles are refused, and equal addresses still require complete-envelope
comparison. `evidence.files` preserves original conflicting bytes before refusing
an affected write. Only string escaping uses a standard-library encoder; NFC,
surrogate, duplicate-key, float and key-type restrictions remain explicit.
Independent native encoding and original completed-byte checks remain separate.
No identity schema, value cache, source lock or normalization rule changes.

`autotqft.verification.closed_object` now owns Python execution and retained
receipts for scalar and multiplicity-bearing presentations. The former flat
executor and `verification.closed_scalar` are removed, without compatibility
wrappers. `scalar_only=True` selects the existing narrow braided-scalar kernel
and rejects other profiles/indexing; it never skips a predicate. The default
retains the existing general fusion/braided kernel. Each route snapshots only
its actual native closure. Current batch, child and campaign consumers use
the public shared kernel/plan helpers and the existing environment owner.
The same owner assembles each ordinary or batch-produced primary receipt and
owns the existing complete batch protocol and implementation-record contract.
Its retained reader accepts the recorded one-shot primary-batch profile only
when the entire batch accounting, selected subject/kernel, actual source
closure and every receipt trace agree. Unvalidated completion cannot retain
scientific results. The one-shot producer poisons all siblings on a shared
protocol failure; the persistent caller retains its worker-poison policy.
Dependent and persistent execution controls do not imply that their retained
implementation profiles are accepted by the ordinary primary reader. No new
schema or live dependency on the flat executors is introduced. See
[current qualification](../STATUS.md#current-code-state).

Both complete receipt reopening and the compact finite-symmetry proof reader
use the same receipt/kernel join: the exact profile, route, full predicate
plan, trace and outcome must agree. A positive receipt cannot contradict its
referenced negative kernel or omit braiding. Neither reader reruns algebra or
requires historical components to match today's source. Z5's implementation
descriptor reader also checks recorded canonical unique names instead of the
current file inventory; fresh execution still snapshots its current closure.
No completed data, schema or resume boundary changes. Public matrix proposal/
identity/result assembly is still separate from the braided scalar entrypoint;
shared execution alone does not integrate that complete consumer.

The `Verify.jl` kernel still checks every matrix pentagon, using exact sparse
contraction internally. The qualified large-block arithmetic shares
`CoefficientFields.jl` with the existing constructor, solver, witness and
equivalence consumers. This is a move of the established exact-field code,
not an additional backend. The verifier independently checks irreducibility,
the selected exact embedding and every transported F value and conjugate
before field arithmetic decides equations. Row isometry is only a sufficient
invertibility certificate: a non-isometry still requires an exact determinant.
Scalar blocks need only an exact nonzero test, not determinant elimination.
With certified conjugates, the isometry certificate also covers smaller
non-scalar blocks; this is separate from coefficient-field selection policy.
For a nonintegral or nonmonic field presentation, the same coefficient-image
owner uses Hecke's existing exact simplification map. It checks unchanged
degree, the new irreducible polynomial and selected root, then transports and
replays every original value and conjugate in that representation. This is
not field-identity canonicalization or a second arithmetic backend. Native
simplification progress goes to stderr and prior verbosity is restored;
canonical output and the complete equation loop are unchanged.
Small-block routing, equation coordinates and complete input checks remain.
The former literal Gram caches are removed, without compatibility wrappers or
persisted intermediate state. The current isometry calculation instead interns
exact signed coefficients and combines equal commutative products within one
matrix. Its local 32,768-product table uses uncached evaluation when full;
it never caps equations or changes determinant fallback. Qualification status
belongs in `STATUS.md`.
The former Cuntz replay-only Julia launcher is retired,
not wrapped. This does not enlarge the live scalar closure or route Z14 through
the Z5-only survivor adapter. The cyclic Corollary-5 source normal form is a
theorem-scoped identity component, not a replacement for its complete
parent-F/positive-verification join.

The obsolete GH local-directory universe generator is retired. Current GH
membership comes from the captured official listings and both qualified exact
replayers; the generic source-universe reader still reopens the entire old
local-mirror artifact. The retained `.std` mathematics is unchanged. A current
captured source occurrence, a parsed invariant record and a historical local
directory entry remain distinct denominators.

The fixed A4 classification-certificate producer and its Python CLI are also
retired. The read-only certificate validator, complete ordinary/twisted
constructors, independent exact classification replay and all theorem/tamper
controls remain. Fresh N/F or N/F/R computation uses those mathematical
owners directly; it does not require reminting a completed two-class artifact.

The proposal-only matrix-fusion-scheme artifact has one Python construction
and validation owner. The duplicate native artifact serializer, writer and
self-replayer are retired. `MatrixFusionScheme.jl` still constructs every
localized symbolic equation independently; its existing test directly compares
the artifact's complete coordinates, polynomials, descriptors, metadata and
product-GL finite paths with that kernel. This keeps mathematical independence
without a second persistence layer. No general matrix quotient or theorem
bridge is supplied by artifact reconstruction.

## 3. Repository lifecycle

Every executable source has one class in
`scripts/source_lifecycle_inventory.csv`:

- `live-core`: a current owner used by an active scientific or repository
  path;
- `claim-scoped`: a named experiment, qualification, mutation, or milestone;
- `historical`: a supported frozen replay with no current import; or
- `retire`: a reviewed predecessor awaiting physical removal.

The inventory gate rejects unclassified source and flat `prototype/*.py` live
owners. Its Python dependency, package-initializer, `sys.path`, and cross-stage
private-call checks cover live `prototype/autotqft/` sources; the Julia include
check covers the selected live closure. They do not yet enforce the same
Python boundary for every live operational script. Two progress scripts depend
on claim-scoped native telemetry and the dashboard depends on the claim-scoped
L0 reader. These are explicit remaining consumer-contraction obligations,
not permission for new live-to-claim dependencies.

The live core owns the proposal-to-retained-result vertical and repository
gates. Claim-scoped experiments, qualifications and independent kernels are
not extra architecture stages. The physical inventory and contraction gap
are recorded in [status](../STATUS.md#current-code-state);
the [roadmap](ROADMAP.md#p1-r--physical-repository-focus-and-usability)
owns the exit conditions.

Lifecycle classification prevents dependency drift but does not grant a
retention or deletion reason. A physical cut begins with a whole scientific
consumer, backend, glue, and test boundary. Its static, dynamic, artifact,
gate, protected-process, and historical dependencies are mapped; the retained
owner is checked against the same proposition; then the predecessor is removed
without a wrapper. A fixed-workload language/kernel cutover follows the same
rule. File age, naming, reachability, or line count alone is insufficient.

Released database bytes, retained scientific artifacts, dated reports, ADRs,
and append-only ledger events remain at their evidence boundaries. Git history
does not replace current scientific capability, but it preserves retired
implementations for exact historical replay when a dated claim requires it.

Unavailable native/debug KB writes are not another scientific stage.
The legacy ingestion command and its exclusive refusal test are retired,
along with the obsolete writing skill. Closed C4 registry activation and
S2/R4/family grade publishers remain at their producing source, not in
current execution. There is no replacement writer or compatibility wrapper.
Exact Ising regression uses the live scalar identity owner and one independent
C6 batch directly. Historical payload, validity and source-universe readers
remain, with their complete validity/coverage view unchanged; see the
[whole-consumer qualification](reports/inactive-native-kb-writer-retirement-2026-09-11.md).

The unused snapshot assembler and temporary short-spine fixture writer are
also [physically retired](reports/legacy-kb-fixture-writer-retirement-2026-09-11.md),
including the exclusive fixture test. Their historical source remains in Git;
no compatibility wrapper survives. Current full identity/collision checks,
complete-category retained reads and historical data readers remain, while
product admission and migration remain separate future work.

The fixed Kac v2 query compiler is retired. Its completed query remains an
immutable input to the actual Kac capture/derivation and primary/independent
source-universe consumers; parameterized queries remain supported by that
capture owner. Regenerating an old list under a newer source-universe binding
does not authorize rewriting the completed list or its data. There is no
replacement query framework.

The based-ring Lean generator owns only source generation and its historical
JSON digest. It reports `GENERATED` / `NOT_CHECKED` until an actual separate
Lean execution supplies evidence. The generic pre-ledger store is retired;
neither generation nor an engine verdict activates a formal or release grade.

The unused K2 spine/event staging publishers and their exclusive filesystem
helpers are also retired. The same module retains its exact identity,
complete-parent/reference/membership, individual event/evidence and collision
validators unchanged. Current category retention and historical database
readers use their existing owners; no replacement writer or compatibility
wrapper is added. Whole-log publication, duplicate event-position and
subject-set admission belong to the still-unactivated future product writer,
not an extra stage of category verification. The
[whole-consumer qualification](reports/theory-control-owner-contraction-2026-09-11.md#unused-k2-staging-publishers)
keeps those boundaries explicit.

The lower canonical-identity staging publisher is likewise retired. Full
identity/envelope comparison and collision quarantine remain at the existing
canonical owner; active category retention does not acquire another writer.

The three multiplicity-free L0 algorithms share one complete-subtree owner,
`L0Exhaustion`, and one command. Reference, partial-canonical and incremental
profiles retain their own counters and claim boundaries; native mathematical
kernels are unchanged. Only whole validated subtrees are reusable, while
fresh replay recomputes the full cover. Historical campaigns stay at their
producing source, and completed canon reads remain outside attempt-resume
rules. The [whole-consumer comparison](reports/theory-control-owner-contraction-2026-09-11.md)
records complete outputs, failure semantics and the ordinary gate.

The selected independent necessary-condition replay now lives directly in
`prototype/jl/src/Obstructions.jl`, called by `prototype/jl/obstructions.jl`.
Primary checking stays in Python `obstructions.py`: after full based-ring
checks, the central element sum(a a*) gives one nonnegative integer matrix
whose largest real eigenvalue is FPdim(C). This replaces per-object Perron
root construction, not any category axiom. The independent Nemo path retains
the sum of squares of the individual Perron dimensions and recomputes from
the complete supplied N tensor rather than consuming Python answers. The native
kernel checks all based-ring axioms, FPdim(C)'s d-number condition,
target-dependent commutativity and the selected whole-N near-group braiding
obstruction. The latter applies only to braided/modular targets and never
invalidates an N/F category. Primary associativity multiplies complete sparse
supports, with unchanged first-failure coordinates; native qualification
remains independent. Missing arithmetic is unresolved and failures
are not obstructions. The old L0 partition and assurance envelopes are not
current inputs; their historical formats and fixed workload remain unchanged.
No solver-skipping, enumeration-coverage or category-validity authority is
added by this diagnostic cut. Its whole-input qualification preserves the
complete original results and affected consumers.

The old fixed sixteen-ring braided campaign and its exclusive reader/test
remain at preserved source, not current execution. The A1 predecessor no
longer consumes them; the strict rank-one control now exercises the existing
independent native replayer's authority and full parent-row checks directly.
Current ring/cohort executors still own fresh arbitrary-input completion.
Removing this obsolete owner does not remove bounded enumeration or turn its
incomplete historical attempts into whole-denominator results. Original
manifests, raw results, failures and completed databases remain unchanged.

Schemas, fixtures, `kb/`, and generated data are not executable owners and
are audited separately.

`source_universe.py` owns the fresh three-source rank-window query alongside
its existing input reader. The query keeps every source-local occurrence,
unknown/ambiguous rank, missing N fibre and outside-window row. It computes a
source-coordinate multiplicity only from complete exact N, with no permanent
rank or multiplicity cap; any unresolved in-window requirement prevents a
whole-window maximum. This is a derived observation, not a category census or
source-correctness certificate. The separate multiplicity-preflight module,
self-sealed envelope validator and writer are retired; their complete
scientific body remains reproducible by this query, with input-to-result
controls at the source owner. Historical artifacts remain unchanged and their
old envelope interpretation is available at the producing source.

The retained external-source architecture consists of source universes,
accepted source semantics, three-database union/policy/scope, the live
complete-N braided-commutativity obstruction, generic exact modular
comparison, and retained A1 theorem/convention review. The two unused A1
approval-document producers and their tests are retired as a complete unit;
their prior match consumers were already absent. The original schemas,
source records, complete A1 evidence and scientific references remain. A
recorded A1 implementation inventory is validated as historical data and its
declared bytes are authenticated at the producing commit, not against today's
filename list. Both completed-run and completed-release entrypoints use the
same historical authentication and whole-family mathematical replay. The
retired producer's current-HEAD snapshot assembly and attempt-only read path
are removed; this does not change whole-ring attempt-resume rules elsewhere.
The existing reader remains the only owner, without a second archive layer.
A selected theorem match must join the actual current complete endpoint and
all source/convention hypotheses; an old approval document is not that join.
The [retirement review](reports/a1-decision-producer-retirement-2026-09-09.md)
records the exact capability boundary. Unresolved source records remain
unresolved. No repository cut may turn an archived observation into source
truth, external-error disposition, novelty, release, or product authority.

The general A1 formulas, ordinary category solver, complete exact verification
and scoped identity owners remain current. Closed level-one cross-path and
levels-one-to-four campaign producers and aggregate readers now reside at
their preserved producing sources; their original complete records remain
unchanged. Current whole-family, formula and independent category controls
belong to the existing A1 qualification owner. It also rechecks all four
original same-N rank-two categories and both F/R identities, preserving the
unique positive-chiral A1 match. The unused origin-v2 candidate envelope,
exclusive test and schema are removed without a successor wrapper. Historical
v1 source provenance and complete F/R category identity remain separate
propositions. This does not replace current whole-ring recovery or activate
an admission, writer or product boundary.

The remaining fixed A1 family-envelope assembler and its private L0 matching
pipeline are also removed after full consumer qualification. General
member construction, native independent q-6j replay, ordinary F/R identity and
origin consumers remain. The existing test checks every original member and
its unique complete-canon match directly; it does not mint another aggregate.
All 16 distinct complete native outputs agree before/after; the full A1/origin
controls and G0/G1 pass. Historical aggregate replay stays at preserved source.

Targeted source-assertion validation is another input to scientific checking,
not a third search coordinate or a parallel theory framework. The retained
claim-scoped FP checker and independent native replay support explicit record
selection in their existing integration entrypoint. A source-field result does
not enter the complete-category positive terminal. Do not restore retired
dossier/admission wrappers merely to execute these mathematical checks.
Complete N/FP construction derives once. Each separate reader derives again
from the full N tensor and compares canonical minimal-polynomial/root-index
values directly, without decoding untrusted roots and repeating equality
algebra. The per-object Perron calculation and independent native method stay
separate. Source-profile replay validates recorded producer bytes through its
existing artifact closure, not against today's producer file; independent
source reconstruction still checks every occurrence and item. This is neither
execution authentication nor source truth.

`autotqft.backends.exact_algebraic` owns shared Python number-field arithmetic,
exact scalar encoding and canonical rational/indexed-root validation. Completion,
scalar verification and identity, matrix/refinement artifacts, independent C7
input and the exact DB profile use that public literal boundary. The legacy
decimal DB profiles remain separate. Literal validation checks a primitive
irreducible polynomial and an in-range index without isolating roots; actual
decoding still selects and roundtrips the exact embedding. It neither repairs
noncanonical values nor proves category validity or equivalence. Process-local
irreducibility memoization is shared arithmetic, not a persisted proof cache.
Primitive embeddings, complete inverse-totient searches and exact real/imaginary
root ordering remain; no approximate root selector, new verifier authority or
native-kernel migration is introduced. Independent mathematical checks remain
separate from this shared input grammar.

`autotqft.completion.representations` owns the dihedral, A4, S4 and D(S3)
constructions. Rotation charges/reflections or Reynolds intertwiners give
complete tensor splitting bases. D(S3) uses the exact graded-character trace
to determine every Hom dimension, skips zero spaces and takes the first
nonzero Reynolds image only for a proved one-dimensional space. The original
row-major first-pivot gauge, all group/grade checks and complete tensor-basis
rank checks remain. Character-only N queries and full construction share that
same multiplicity calculation, not an external fusion table or persistent cache.
Full F uses one exact field-matrix
basis-change owner with explicit projection/injection orientation and full
multiplicity indices. Its exact matrices use a consistent sparse layout;
Kronecker products visit only nonzero factor coordinates, and row flattening
preserves the full ambient shape and established basis order. Sparse storage
does not remove equations, zero output coordinates, rank checks or exact
intertwining/basis-change residual checks. R uses the actual flip, invariant weighted flip or
graded group action. A4/S4 share inverse-action Reynolds projection: an adjoint
is not substituted for the inverse in nonorthonormal rational coordinates.
Complete character, intertwiner and basis-rank checks remain. A4 keeps its
exact normalized gauge and selected fusion-only cocycle. The S4 default uses
rational first-pivot bases; the three-fermion equivariantization uses Q(i),
explicit V4 weights and fully checked coherent S3 tensorators. Its Reynolds
decomposition uses the actual tensor characters, not the ordinary product
of irrep characters. The construction changes F as well as R; it is not a
braiding option on unchanged Rep(S4). Both variants use the same complete
basis owner and return ordinary untrusted specs. No floating recognition,
external F/R lookup or additional workflow is needed.
Even and odd dihedral parameters share the same rotation/reflection owner;
the even case includes all four one-dimensional irreducibles. N-only reads
use exact character inner products (complete Fourier sums for dihedral
groups), without constructing unused intertwiners. Complete F/R still
constructs every required Hom basis. The old dedicated field arithmetic,
character row solver and separate dihedral module are removed. The realization
reader retains its original proof-summary and immutable-fixture semantics.
These APIs return untrusted complete spec@v3 data to existing verification,
identity and evidence owners, not another workflow. A registered proposer
family, unitary gauge, modularity or TQFT interpretation does not follow from
construction. Qualification scopes and open receiving profiles are in status;
selected examples never become a fusion-ring categorification census.

The same Python owner now contains `group_representation` and a minimal fresh
spec CLI for dihedral, dicyclic, A4 and affine-prime groups, preserving the
generator-derived inclusion/projection gauges. Its cyclic-normal-subgroup
construction uses exact rotation charges: a primitive rotation forces every
off-charge intertwiner entry to zero. The remaining reflection equations use
Q or Q(i), not an unnecessary growing cyclotomic field. Complete Fourier
character sums, all remaining generator equations, splitting ranks and dual
bases are retained. Affine primality is checked exactly, without a probable
prime admission. Dicyclic x^2=a^n uses C4 phases for odd parameters and V4
signs for even parameters. All F/R comes from the existing exact basis owner.
The dihedral and generator-derived consumers share one Hom-equation solver;
its explicit row/column variable order preserves their distinct existing
basis gauges. This is an internal basis convention, not a public search option.

The native constructor and four thin generation/replay entries are removed;
their original scalar/matrix consumers share the existing native regression
file. Its verifier, emitter and literal counterexample checks remain native
and separate from Python construction. No new proposal program, parameter
schema, verifier shortcut or completed-data migration accompanies this cut.
Current integration qualification and exact tested parameters remain in status.

The fixed 3,848-occurrence reference-scope producer is retired. Its existing
reader checks recorded implementation metadata, the exact bound policy, union
membership, every occurrence and all routing counts without requiring today's
source bytes. It is not a new source replay or an authentication service.
The same `solver_verifier_three_database_reference_scope` owner exposes
`prepare_reference_inputs`, reopens every bound exact invariant and checks
its source/record/profile/N correspondence; the duplicate input owner and
exception wrappers retire. Its one checked document and invariant rows feed
the seven rank/N action buckets directly. There is no private frozen-scope
capability, separate hashed action-plan envelope or replay of that plan.
Ranks are checked before deduplication; booleans/floats cannot hide behind an
equal integer. Original scope identities and bound artifact checks remain.
Noncanonical but exactly bound invariant JSON
remains valid input. The two complete
unit-fixing fibre algorithms remain unchanged. Original scope bytes and their
producing sources remain available. The policy reader returns its complete
assignment list with the checked document, avoiding repeated full policy and
union replays inside one scope read. Its configuration comes from the existing
checked-in policy data, not a second literal copy in Python. The recorded
selector source metadata is checked against that record, not today's code;
the full occurrence, native-semantics and invariant joins remain. This is not
fresh external-source authentication. The frozen policy boundary is unchanged;
this cut does not introduce arbitrary new source scopes or comparison authority.

The candidate-centered equivalence reader also treats recorded implementation
hashes as provenance, not a current-code lock. Because its older terminal
records are not self-contained checkable certificates, it still replays the
complete exact pair claim on the bound input bytes; a proof-kind string alone
cannot establish equivalence or distinctness. Fresh construction captures each
input and its implementation once. The own-reference-universe release reader
checks the original definition, data tree, source snapshot and full counts,
without reopening current replay source files. Neither change remints old data
or treats a hash as mathematical evidence.

The claim-scoped N/F/R primary-artifact consumers share their existing registry's
public identity mint/check boundary. `identity_domain_registry` owns both the
registry schema and the indexed current identity view; scalar, matrix and Atlas
consumers import it directly. There is no predecessor module or compatibility
alias, and neither original registry bytes nor independent native checks change.
`autotqft.evidence.matrix_artifact` owns
the common F/R canonical decoding, complete entry checks and replay transport,
with explicit F and R coordinate/parent profiles rather than duplicate modules.
N stays in `atlas_n_primary_artifact`; ordinary and independent native checks
are separate mathematical implementations. Each logical presentation is checked by
the same complete dense-coordinate decoder and canonical reconstruction used
for physical input, including types, ordering, bases and conventions. Checked
parent data are local to one operation; there is no persistent validation cache
or acceptance token. F coordinate enumeration joins all admissible fusion paths
instead of scanning impossible label blocks, including rectangular domains for
not-yet-validated N. This remains decoding, not category validity. The ordinary
and independent genuine-multiplicity F/R kernels retain their distinct roles.
The two current registries are ordinary read-only indexed data: their complete
recorded declarations and detached lookup results remain checked, without custom
factory-token, copy-denial or process-sealing machinery. Completed artifacts and
their identity domains are unchanged.

## 4. Proposal lanes and methods

Scientific coordinates and proposal mechanisms are orthogonal:

```text
coordinates: category | symmetry
methods: deterministic | LLM | GAP | literature-informed | human | other
```

A proposal method has no validity, identity, equivalence, novelty, release, or
writer authority. Every accepted slot enters the same complete materialization,
qualified verification, SP2, retention, and reopen boundary.

The public worker exposes this as `propose → validate`, with no duplicate
unverified construction verb. The validation call passes the existing fresh
whole-proof output to the evidence owner. Independently reopened proof may
survive a later identity failure; it remains verification evidence rather
than a successful search result, reusable attempt state or mutable database.
The evidence owner's public `run_real` and `reopen` call their stage owners
directly, with no production test token or alternate operations table. Fresh
execution reopens the complete staged directory before atomic rename and
returns that checked summary. An independent later read checks the recorded
directory afresh, including corruption and missing members; no path cache or
current-code seal substitutes for those checks.

`completion.finite_symmetry.complete_candidate` owns the supported finite
scalar constructor bindings. Evidence and verification use that same table;
there are no per-family completion wrappers or parallel route inventories.
`autotqft.search.presented_scalar` is the passthrough family of that table
(ADR 0057): it binds one complete scalar presentation emitted by an
untrusted generated method together with the method provenance and exact
input, copies it, and proves nothing; the unchanged verifier, identity and
evidence owners decide every presented candidate.
The mathematical constructor modules and their distinct domains remain intact.
The live `search.candidate` parameter envelope and its shared
`theory-candidate@v1` schema remain. The separate flat generic candidate,
discovery-campaign and campaign-context programs are retired; their extra
campaign/snapshot wrapper is not required by current parameter proposal or
direct exact-N/F/R inputs. The unconsumed discovery-plan compiler and global
product-phase gate are also retired, with no replacement planning layer.
Their declarative registries and original schemas remain; actual completion,
receipt, coverage and identity owners enforce the claims they execute.
Product/genesis obligations are not waived or made launch-ready, and optional
stronger profiles cannot erase a proved lower-profile object. The live
theory-boundary registry and its source-blind environment consumers are
unchanged. Historical data remain separate. Source-universe readers use
`evidence.exact_json.loads_source_json` for their recorded, possibly
noncanonical metadata, without weakening the canonical exact input reader.
Proposer, child, pair and cohort consumers obtain external-source names from
the existing `verification.environment` owner. Their scientific parsing,
source-blind filtering and independent replay mathematics do not change.

`search.candidate.load_parameter_candidate` returns the checked envelope,
parameter and frozen bytes from exactly one source: a source root or supplied
immutable bytes. The evidence reader passes those actual bytes to completion,
so a later file replacement cannot substitute a different input. Both public
boundaries still validate their inputs; there is no trusted-input bypass or
persistent cache. Historical v2 construction replay uses the same byte route
without recreating source files; ordinary v3 reads do not reconstruct categories.

The rapid symmetry coordinate keeps compact exact-construction owners:

- `search.pointed_quadratic` covers V4, `Z/2 x Z/4` and `Z/3 x Z/3`
  through one formula and exact-root implementation. It also owns the original
  eight V4 sign-bicharacter matrices as `BICHARACTER`: shared complete pointed
  coordinate/document machinery, distinct parameter shapes and original gauges.
  The old standalone bicharacter constructor is removed, without an import
  compatibility wrapper. Its parameter/stratum IDs and component-ID rule stay;
  fresh source references change, while completed evidence reads its producing
  bytes. The quadratic profiles' read-only
  `parameter_orbits` query uses `identity.spine.abelian_automorphisms` to
  partition every source ordinal by the full quadratic-trace action. The
  existing finite-symmetry and extension programs expose this view, leaving
  strata and explicit repeated proposals unchanged. All selected representatives
  still need complete N/F/R verification and SP2 identity. The shared group
  generator also serves near-group source orbits; Aut(G) is not a physical
  symmetry action. The odd-order profile shares the same constructor;
- `completion.tambara_yamagami` materializes complete normal-basis TY N/F
  from exact group, character and tau/character tables. `search.braided_ty`
  owns elementary-2 braiding and the explicit `V4`/`E3` family objects;
  callers use those objects directly, without a second V4 forwarding API.
  The finite parameter list constructs its stratum once per operation.
  Its public `parameter_orbits` view uses the same exact abelian-group action
  on the full quadratic refinement, retaining tau and the final braiding sign.
  Polarization determines the bicharacter; the preserved Gauss sum fixes the
  remaining normal-form braiding. This partitions source parameters, not
  verified categories or SP2 identities. Explicit repeated proposals and the
  original full stratum remain available.
  `cyclic_four_fusion(p, sign)` is a complete N/F construction API, not a
  registered braided proposer, verified result, physical symmetry or N/F/R
  lattice export. All these supplied coordinates remain untrusted until
  ordinary exact verification;
- `search.quantum_group` declares the bounded A1 level-1–4 and fixed
  SO(5)₂ search domains. `completion.quantum_group` owns native invocation
  and full primary accounting, using one `jl/quantum_group_generate.jl`
  serializer/entry over the separate unchanged `A1WZW.jl` and
  `OddMetaplecticSO5.jl` exact formula kernels. General positive-level A1
  generation is not capped by the public search window. Canonical verification
  establishes validity, not a fixed expected-SPEC hash.
  `jl/a1_formula_check.jl` independently reconstructs every A1 formula,
  monodromy and canonical twist and runs the general category/classification
  checker on one primary output. Its mathematics is unchanged; it is not an
  origin or release writer. Current controls use ordinary complete SP2,
  preserve original members/cross-paths and full L0 joins, and check the
  source firewall and generation beyond the public window. The redundant
  S1 Python manifest/origin wrapper and special spine entry are retired;
  historical governed aggregate/origin reads use their producing source.

These owners produce complete data, not search conclusions. Their current
finite parameter spaces are deterministic-floor-saturated controls and remain
outside broader campaigns. `Z/4 x Z/4` is not a live profile; its fixed
rank-16 objects are performance subjects for the existing identity kernel.

Fixed S1/S2 aggregate owners, model/slot orchestration and the S2-specific
external comparison are retired from current main. The general local proposal
contract, complete constructors, ordinary category bridge, reference-input
preparation and independent complete based-ring fibre algorithms remain.
Closed aggregate and comparison reads use their producing sources; current
per-candidate and reference-mathematics controls preserve the complete original
outputs. Missing historical construction attachments are not repaired by
rewriting completed observations.

`identity.complete_scalar` directly computes the original full SP2 signatures
for pointed rank at most nine with nonzero 24th-root F/R coefficients, and for
rational scalar rank at most eight, including nonpointed and zero-support inputs.
The complete ten-case dihedral comparison keeps rational rank-nine identity
native: Python took 35.00 seconds versus 15.17 seconds native on that case.
Primary verification independently qualifies rational rank nine; the two
backend bounds are not required to coincide.
Exact phase products become integer sums. Rational products use `Fraction`,
the full nonzero-support character matrix and its saturated HNF. Each distinct
support reuses only its local matrix basis; every coordinate and every Aut(N)
action still contributes, and the minimum is over the whole serialized
signature, not a weaker trace. `identity.spine` exposes the canonical
N, source transport and conjugated full automorphisms from its existing bounded
cache, returning detached values. The public based-ring payload is unchanged.
This is backend dispatch, not a category-rank or equation cap. Other inputs
and explicit interruptible wall budgets use the original `ScalarIdentity.jl`
process route. It remains the sole Julia owner of these scalar identities.
Claim-scoped `Spine.jl` retains distinct legacy catalogue/routing propositions.
There is no new identity schema, supervisor or general language framework.

The claim-scoped `solver_verifier_equivalence_executor` owns scalar and matrix
proved-parent C7 calls. Their pair contract, implementation-source assembly,
transient Julia input staging and receipt assembly are shared. Scalar
character-lattice decisions, matrix full-gauge decisions, nondefault coefficient
homes and persisted matrix certificate replay retain their different premises,
failure meanings and native mathematics. There is no compatibility executor;
the selected-partition consumer calls the owner's public matrix checks.
The complete original scalar/matrix controls share their existing test owner
and exact parent fixtures, without combining the scientific propositions.

`identity.scalar_quotient.terminal_braiding_partition` checks every supplied
F parent's proved nonempty or empty R domain and the complete positive joint
quotient. It returns the checked partition directly, with no additional
runtime observation, proof receipt or ambient-family coverage claim. Its
recorded-partition reader binds original R4 accounting receipts to that same
complete partition and original wire format. The separate receipt-producing
accounting module is retired, not its positive/negative predicates or old data.

The claim-scoped `solver_verifier_category_v2_candidate` owns the complete
proved-pair → finite selected partition → archive/read workflow, including
classified comparison subjects. The former cyclic-survivor handoff and its
separate test are retired; there is no compatibility import or intermediate
material wrapper. Its general matrix route still consumes proved parents and
replays the terminal matrix result through the existing exact executor. The
cyclic near-group theorem route explicitly binds every complete parent to its
source/F/metric premises and is never substituted for general matrix C7.
Planning indexes the supplied equivalence edges once; connected classes still
need spanning proofs and every pair of class anchors needs exact distinctness.
The owner checks external records fully, then passes checked values within
that operation. Fresh archive reads still join actual parent receipts and
mathematical results, without current-code equality or new algebra. Recorded
schemas and archive bytes remain unchanged. Standalone historical
evidence/membership formats continue to use their producing source.

`autotqft.identity.spine` is the one primary Python owner of the exact
unit/duality-layout minimum and full BR/SP2 envelopes, including the recorded
NOCAT identity designation. A designation alone proves no nonexistence or
validity. `evidence.reference` owns full canonical-identity references and
collision comparison. Claim-scoped L0 release owns complete leaf decoding and
replay at its existing boundary. The unconsumed product-v2 KB/event/origin
implementation is retired; its proposed formats use their producing source,
not a compatibility layer. Existing short-ID catalogue readers and original
data remain unchanged. Consumed product origins/events, migration and writer
activation remain future M4 requirements.
The pruned search owns tensor identity, not associativity or category validity.
Independent full-permutation controls live in the existing canonical-layout
test, not in production; SAT controls also use that genuinely exhaustive
oracle. The separately implemented independent C7 mathematics remains separate.
The canonical-layout controls also retain the separate Smith/HNF integer
kernel and saturation oracles, full envelopes and reference-collision tests.
Claim-scoped Python N enumeration uses one dual-conjugacy representative per
cycle type and exact associativity polynomials over Frobenius-orbit variables.
Normalization never divides by a variable; x²=x applies only at multiplicity
bound one. Duplicate and zero polynomials need no repeated evaluation. Every
accepted complete tensor still passes ordinary N verification and canonical
isomorphism deduplication; this is not a category-completion shortcut.

The DeepSeek Harness proposal host (ADR 0054; `integrations/dsh/`) is the
tools-on model arm and the interactive exploration surface. The web-only
`operator` role (`autotqft.realization.operator_program`) is an operations
helper over directories of run roots: a current-format inventory, a fixed
transition table over the existing prepared-task writers, and an
approval-gated tmux dispatch of one role; it owns no science and writes no run
manifest. Its live Python
owners are `autotqft.dshworker` (one worker per harness process over stdio
JSON-RPC), `autotqft.search.programs` (program manifests and verbs: the
constructor-backed `finite-symmetry`, `extension`, and `stacking`, the
proposal-only `rings`, `symmetry`, `gauging`, and `orbifold` whose `propose`
is the typed nonresult `unsupported`, `free-exploration` with its
quarantined `propose_program`, and `method-development`, whose verbs
freeze a model-proposed method, execute it only inside the confined
execution backend owned by `autotqft.realization.lattice_research`, write
candidates through the presented-scalar family, return typed diagnostics,
let the worker alone qualify a version and revoke it after a later blocking
experiment, and reuse a qualified version only from an explicitly authorized
method root on fresh inputs), and `autotqft.search.stacked_scalar` (the
Deligne-product constructor, bound into the finite-symmetry verifier route
set and the verified-category result schema). The `finite-symmetry` verb owner
also implements `extension`; there is no second extension verb implementation.
It selects only requested parameters from ten constructor domains:
V4 bicharacter, V4/Z2 x Z4/Z3 x Z3 quadratic, braided TY V4/E3 and dihedral
representations with rotation orders 3–12, plus A1 levels 1–4 and fixed
SO(5)₂ and the fixed untwisted S3 Drinfeld double. The fixed domains use `{}`
and A1 uses `{level: k}`, not new launch protocols. `search.representation`
binds the existing dihedral and S3-double Python constructors into the shared
completion and ordinary verification/identity/evidence path. It has two
explicit domains, not another executor or a general group plugin framework.
The dihedral output is complete symmetric braided N/F/R, not modular data
or an asserted physical action. The bounded parameter window is explicit.
The S3 double supplies complete nonpointed N/F/R; a conditional trivial
double-braiding center does not supply ribbon or physical-action witnesses.
The default frozen S1 request and all existing output contracts are unchanged.
Family selection grants no new coverage or model-performance claim.
Stacking preserves injective
object pairs through nested products and accepts complete exact algebraic
scalar factors. Its public `product_spec` coordinate entrypoint can also
restrict to explicit simple pairs after complete unit, tensor-closure and
dual-closure checks. It constructs that subcategory's complete F/R universe,
not a truncated ambient verification. The existing stacking parameter still
means the full Deligne product. The same worker also accepts explicit
`subcategories` through the distinct `autotqft.search.scalar_subcategory`
parameter/constructor. It selects a unit/dual/tensor-closed simple set from
one retained complete scalar parent, materializes all child N/F/R in its
inherited basis and uses the ordinary verification, identity and evidence path.
`list_retained(include_structure=true)` exposes complete N, exact
self-braiding, its invertible fusion group, adjoint/universal grading and scalar double-braiding diagnostics, not all F/R or a physical
symmetry action. The transparent simple set checks every positive fusion
channel, with an exact nontransparent witness for each excluded object.
Scalar commutativity permits one unordered-pair product for both orientations;
unit channels are explicitly accounted as one. This shortcut does not apply
to matrix multiplicities. The diagnostic is conditional on separate complete
category validity and grants no pivotal, ribbon, bosonic or modular structure.
The same products supply every simple object's centralizing simple set.
Intersecting rows for a selected full fusion subcategory gives its centralizer,
which need not equal the ambient transparent center. The worker uses these
labels through the existing full-subcategory proposal and complete verifier.
The explicit `list_subcategories(parent_id)` query reuses the existing complete
generated-closure lattice and one ambient double-braiding relation. Its pages
retain the full denominator, each embedded simple set, its ambient centralizer
and its internal transparent center. No new constructor, schema, validity
authority or independent arithmetic engine is introduced. Conditional
non-degeneracy is not a ribbon/modular TQFT certificate or an identity quotient.
An exact result-ID query routes using an untrusted header, then completely
reopens the selected proof and checks its returned ID. It does not re-read all
unrequested proofs, cache a path verdict or change ordinary full-inventory
semantics. Actual damaged/repaired roots remain observed on every call.
Explicit product/subcategory proposals use that same selected-root read;
omitted or empty pair selection still reads the whole allowed inventory.
The requested deterministic prefix is generated lazily in the original pair
order, without constructing and discarding an entire quadratic pair list.
No requested slot, complete factor, proof or failure disposition is omitted.
The shared N-only owner `identity.spine` derives every two-sided invertible label directly
from N, checks its complete multiplication/inverse table and group laws, and
reports abelianity rather than assuming it from a constructor name. This
N-only query uses Python integer work, not F/R algebra or a repeated full
presentation check. Its labels select the maximal pointed full subcategory;
the full child still passes ordinary verification. The labelled table is not
a canonical group-isomorphism identifier, a construction group, an associator
classification, a grading or a physical action. The existing category-input
development view exports this group and the adjoint/universal grading through
the same public functions; it introduces no scientific schema or fresh F/R
verification. Old prepared tasks retain their original complete category
bindings. The [input contract](design/category-proposal-input.md) defines the
distinct roles, premises and receiving scope.
This N-only owner also computes the adjoint closure and its connected-component
universal-grading group, sharing the existing primary based-ring algorithm.
The N-only query does not import the F/R construction backend, enumerate all
subrings, inspect F/R or repeat category
verification. Its category interpretation requires the separately verified
retained parent. Neutral degree `1` supplies the adjoint full-subcategory labels;
other components need not contain the unit or form fusion subcategories.
The independent exact profile still uses exhaustive subsets and the `xy*`
relation. Neither grading nor invertible-object data supplies a physical action.
The braiding diagnostic uses the existing bulk exact-product owner; ordinary cheap root listing is
unchanged. Selected subcategories still traverse complete construction,
verification, identity and retention. Neither operation grants ambient
coverage or an automatic model trial. The primary based-ring
structure owner reuses its generated-closure algorithm; the separate independent
census still exhausts every subset. A worklist visits each ordered product
of the final generated set once, including both noncommutative orientations.
The legacy factorization consumer also uses this complete subring census,
preserving basis-order witnesses and unresolved exact determinants without
enumerating nonclosed subsets. The older target-N/all-embedding proposer
retains its distinct full-fibre capability and uses the existing support-join
complete-coordinate checker rather than another six-loop implementation.
It binds locally copied parent/target inputs once and restricts the parsed
parent coordinates once per subring. Every map in the independently checked
complete isomorphism fibre still produces a separately checked complete child;
no persistent cache, output deduplication or equation cap is introduced.
`backends.algebraic_products` keeps rational work in Python
and exact fourth-root exponent arithmetic there; other nonrational products
use the existing QQBar codec in bulk. Every
product still crosses full verification and identity; factor provenance has
no validity authority. `verification.scalar_spec` computes the complete
coordinate universe by joining fusion supports, without assuming the proposed
ring is already associative. `autotqft.search.finite_symmetry_task` owns the frozen S1 request bytes
that the claim-scoped standalone runner and the dsh finite-symmetry arm
both send (the S1 byte-equality control). The TypeScript bundle owns the
harness side only: tools derived from the manifests, the native firewall
with the task-slot and validation budgets and the per-method allocation
caps, accounting, the accounted run surface that has the worker check the
manifest against its contract and writes `autotqft-dsh-run@v1` last, and
the browser surface. `scripts/dsh_yield_report.py` reads manifests by
method label; `scripts/dsh_allocation_controller.py` (ADR 0051 D3) moves
discretionary proposal slots between deterministic enumeration and model
selection from terminal outcomes only. Every validation goes through the
same public `run_real` bridge; the worker reports the typed outcome, the
stage reached, and whether the exact verifier proved the presentation,
classifying resource, runtime, contract, and untyped stops as `unresolved`
and domain refusals as `unsupported`; only a typed exact rejection is
`verifier_rejection`. A declared identity wall budget
(`AUTOTQFT_IDENTITY_WALL_SECONDS`) is an operational stop typed as
unavailable, not a verdict.

Each finite-symmetry validation retains its result through
`autotqft.evidence.finite_symmetry.run_real`; the closed two-family campaign
has retired without a replacement campaign framework. Fresh finite-family builders check
their mathematical input domain and build each output directly; they do not
immediately replay a supplied-document validator on that same output.
Untrusted parameter/document boundaries and the ordinary complete-category
verifier remain distinct. Recorded ruleset component references identify the
actual producing code; completed results are not checked against today's
source ruleset. The standalone development control arm is a
direct, zero-tool local Codex call owned by
`search.pointed_bicharacter_proposer`. A local ignored command list may
advance across configured Codex commands only on explicit quota failure; the
project never reads or copies Codex auth. Release later uses the same response
contract over a separate API transport and credential. Per-invocation context
limits exclude project/global guidance, memories and skill descriptions;
plugins, hooks, agents and web search are disabled. Generic Codex instructions
remain, while observed tool use rejects a proposal. This is a qualified local
CLI context, not an assertion of identical hidden compute or bare-API context.
The same pure event checker serves transport and completed-capture review.
It permits only the specifically qualified skill-description-omission warning
in a completed zero-tool turn; unknown errors, tool events, incomplete turns
and final-response disagreement still reject. Rechecking immutable completed
response bytes neither resumes model context nor makes another model call.

The category coordinate uses the retained causal attempt boundary: exact
solver/ring-runner normal returns are archived and completely accounted before
batch verification. R4 and Z14 claim-scoped experiments consume these or
narrow exact Cuntz/compiler owners; they are not additional live architecture
stages. GAP may support group, cohomology, orbit, or representation
subproblems, but is not presumed to solve generic symbolic pentagon systems.
Backend selection remains proposition- and fixed-workload-specific.

Fresh cyclic source completion uses the strict invariant-artifact constructor
through the existing Python completion/evidence owners. The old seed-survivor
compiler, CLI and exclusive test are retired without an adapter. Historical
compilation schemas and Python proved-parent/inventory readers remain: all ten
complete Z5 source/F correspondences and recorded positive proof joins are
qualified. Source completion is not ordinary category verification, and neither
alone establishes generic matrix equivalence or a selected category partition.

`verification.cyclic_near_group.replay_source_parent` checks the additional
source/parent/metric premises against one resolved positive fusion receipt.
Python resolves every recorded dependency and checks the native result's exact
inputs and complete denominators. The small native entrypoint reuses the
strict source/Cuntz constructor, compares all emitted N/F bytes with that
parent, and checks the complete identity-Gram witness through the existing
metric verifier. It neither repeats general parent verification nor accepts a
saved generation Boolean in place of this mathematics. Its report supplies a
premise, not a category-pair verdict. The existing category-v2 handoff now joins
that report's source, complete parent and positive proof as archive dependencies,
then applies the full canonical source-tuple criterion under an explicitly
selected theorem assurance. Each parent is checked once per fresh partition;
the existing graph and archive owners retain complete selected membership.
Recorded reopening rechecks bindings, exact tuple comparisons and graph
semantics, without algebra, current-source locks or an authenticity claim.
The common matrix C7 adapter and default historical registry remain separate.

The standalone relative-coefficient-home experiment driver and exclusive test
are retired. General field construction, descriptor reconstruction and the
actual non-default C7 path remain with their existing owners. Their necessary
factor-progress and complete F/F-R coefficient controls now run in the existing
matrix parent-receipt test, without a replacement experiment wrapper.

The claim-scoped scalar/A1 proposal boundary has one owner,
`solver_verifier_proposal_adapters.py`: single-presentation F, per-F R,
finite-domain F/R and A1 construction retain the same request/bundle and exact
origin/evidence accounting. The former additive v2 owner and its duplicate
test file are retired, not wrapped. Existing causal consumers still separate
preparation from producer execution; neither acquires verifier or coverage
authority from this consolidation.

The same proposal owner now supplies untrusted covered scalar-F and joint-F/R
quotient candidates. One claim-scoped `identity.scalar_quotient` owner replaces
the two flat Python quotient modules. Its separate F and joint-F/R entrypoints
validate their different positive-family premises: complete F coverage versus
every per-F R cover and its dependent children. Shared partition accounting,
source staging and portable reads do not merge those propositions or promote
this claim-selected owner into ordinary live search. One native
`scientific_scalar_quotient_driver.jl`
then replays either the complete F relation or the complete joint F/R relation
under an explicit profile. Runtime/progress/result plumbing is shared;
coordinate reconstruction, quantifiers and exact membership mathematics remain
distinct. One two-profile progress consumer retains both complete native
controls, including failed observers and malformed members. A dedicated
post-archive proposer/handle module is retired; ordinary closed-artifact
publication and physical reload preserve the same candidate/archive bytes.
No factory token or persistence result becomes mathematical authority.

Spherical/ribbon subject identities also use the existing flat current
identity registry. Its entries contain all 69 complete profiles from the old
base-plus-successor overlay unchanged. The duplicate resolver and exclusive
test are retired; complete original subject bytes, parent and Drinfeld-lineage
checks remain. Original registry artifacts and their frozen-source readers
are preserved. This removes control duplication, not refinement mathematics
or the distinction between structural identity and a scientific proof.

Lossless proposal/origin transformation belongs to
`completion.contract.project_materializations`: both actual materialization
and normal-return replay use it. Byte duplicates share a proposal while every
solver-order occurrence and content-bound origin remains. The scalar/atlas
producer output contract belongs to the proposal adapter, including exact N
parent and per-F R preservation. Replay checks the recorded outcome against
the bundle, full witness and invocation topology, and exact retained bytes;
it does not maintain another copy of those transformation or shape algorithms.
The adapter's `atlas_evidence` operation projects the same complete coverage
candidate and witnesses on materialization and read, including empty positive
families without inferring emptiness. The batch archive now owns the whole
scalar/atlas/A1 normal-return reader; the separate replay module is removed.
Stored replay receipts are compared to a reconstruction from the whole original
return, not validated by a second hand-written copy of their generated fields.
This same-implementation protocol replay is not independent mathematics.

The closed-artifact owner now exposes `publish_archive` and `load_archive`,
without a persistence-session object. Publication accepts original root
references and byte assignments, validates the full graph once, writes objects
before the root and compares all persisted bytes before returning its complete
physical snapshot. A later read repeats the full profile/dependency checks.
No process-local validation token, cached proof, changed-code lock or new
archive format is introduced. Memory exhaustion during either profile callback
remains operational failure, not completed structural rejection. Partition
consumers retain their separate pre-publication mathematical joins.

Normal-return persistence uses the existing batch archive owner,
`solver_verifier_normal_return_batch_archive_candidate.py`. Its `archive_batch`
accepts the adapter's complete retained batch directly. The separate v1/v2
bridge object and producer are gone; the historical bridge envelope remains
an unchanged wire artifact. One complete producer-specific replay precedes
publication and another checks the post-publication physical snapshot. The
archive reader reconstructs every origin and checks the shared v1/v2 outcome, proposals,
certificates and frontiers. It does not trust a process-local factory, invoke
solver/verifier algebra, or apply current-source locks to completed archives.
The fixed route prefix locates the one producer-return document without
decoding every retained specification; its complete schema/content binding and
the full closed inventory are still checked. The linked bundle owns request
validation, and the replay owns invocation topology, without duplicate outer
checks. The existing archive test owns both synthetic adversarial controls and
an explicit `--native` complete F, dependent R, full-domain F/R and A1 path;
the separate proposal-adapter test and duplicate fixtures are retired. No
mathematical test is replaced by a synthetic archive success.

`archive_batch` and `load_archive_state` call the existing closed-artifact
graph/persistence owner and return the complete physically checked state. The
actual attempt uses that checked state directly, without a second batch locator or
immediate repeated read. Standalone multi-selection and archive-aware
validation take the explicit path/manifest and each perform one complete
physical read. The separate archive-session class, locator, load/selection
wrappers and singleton validator are retired. All recorded root, bridge,
selection and v1/v2 semantics remain unchanged. The legacy selection literal
`fresh_loaded_capability_and_proposal_id_only` denotes this freshly checked
state, not a process token or factory authority. No closure algorithm, archive
format, source data or recovery unit is replaced.

The completed causal-attempt handle stores locators and display metadata,
not a reusable loaded state or a nested batch capability. It and the
archive-qualified verification record are ordinary frozen dataclasses, not
token-gated, manually sealed capabilities. A copied locator grants no replay
or recovery exemption; the existing receipt evidence keeps its own boundary.
Each intent read,
proposal-batch read, selection or verification reopens the three physical
roots. Within that transaction the batch is reconstructed once. The normal-return
owner supplies its exact original-v1 source subset and complete owner selections;
the outer attempt does not repeat that reconstruction or rehash the same checked
proposal bytes. Malformed selection shapes are rejected before archive I/O.
These projections have no independent persistence or verification authority.
Singleton
and multi-member verification share the existing batch executor; each
selected F or dependent R still receives its complete mathematical checks.

The same attempt owner exposes `find_braided_positive` for an arbitrary scalar
N input. It uses one proposer and one verifier session, verifies each whole
opened batch, and stops later parents only after a proved complete braided
witness. Its result is a process-local collection of the existing attempt and
verification records, not a new result/receipt schema. Missing witnesses do not
prove nonexistence; operational failures retain their typed nonterminal
exceptions and already-published roots. The old standalone braided-positive
campaign/result wrapper, exclusive test and schema are retired. Its historical
aggregate can still be read with its producing source; current code reopens
the original complete attempt archives directly. Input campaign construction
remains a separate existing operation. Bounded-cohort readers use the attempt
owner's complete verification-summary check and retain their own all-parent
coverage and exact parent-to-child joins. Existence search and finite-window
completeness are not interchangeable.
Selection documents retain every origin; a subset gains no family coverage.
Historical receipts keep their recorded execution routes and source bytes.

The same attempt owner assembles and physically reopens whole recorded
F and dependent-R verification selections for bounded consumers and cohorts.
Fresh assembly consumes the just-computed immutable verification wrappers and
checks their exact attempt/terminal binding; it is not a new physical read.
Later record consumption reopens the complete three-root join once and checks
every selection and receipt subject. Neither operation mints a proof from a
stored receipt. Direct F completion uses `supervise_scalar_fusion`, followed by
the handle's `verify_many` and the existing complete-record assembly/reopen
functions. The unused F-only discovery CLI and outer result-envelope owner
are retired without a replacement module. Its complete scientific control and
shared test fixtures remain. Historical experimental outer envelopes retain
their schemas and exact producing revision, not a current compatibility API;
their underlying completed attempts and members still reopen through the
general owner. No completed data is rewritten or subjected to new code locks.
Dependent-R discovery retains its positive-parent, complete opened-batch,
parent/child order and first-positive stopping rules and original result schema.

Rank-four attempt recovery retains only complete reopened ring units and
freshly reexecutes verification before identity/publication. Its production
adapter and bounded-cohort reader share the attempt owner's complete
F-to-R parent-join predicate, while retaining their own physical archive,
request-order and all-parent coverage checks. Operational errors propagate
without becoming malformed-data or mathematical verdicts. Qualification now
includes the actual producer/archive/adapter path, not only synthetic recovery.
This does not relax whole-ring attempt compatibility or completed-DB reads.
Its production
owner has no separate test-observation result producer or exported
implementation aliases; tests inspect internal prepublication state directly.
The public execution/publication boundary and persisted formats are unchanged.

Coefficient-field factorization owns its native observation at the shared
exact boundary, not in a special experiment launcher. When observed, Hecke
method/subphase timings go to stderr and verbosity is restored on exit;
structured start/return/failure events remain separate from mathematical
results. A native atomic call can still lack an internal work denominator.

Reading an archived producer descriptor checks its recorded canonical names,
counts, digests, identity and authority flags, not today's physical file list.
New producer startup additionally enforces its complete current inventory.
This separates immutable evidence from current execution without retaining
old code wrappers or turning a record into a resume capability. The outer
cohort-summary reader likewise validates its recorded result/freeze join;
fresh execution remains current-bound.

Resource budgets belong to execution, not category equations or verifier
authority. Current design targets approximately 32 GB per complete heavy task
with small controlled overruns; the 8 GiB toy profile is not a hard constraint.
Use the [operating policy](INSTALL_AND_OPERATE.md#memory-budget-and-host-safety)
for units, aggregate concurrency and actual host-safety stops. Do not introduce
an extra framework or defer a qualified scientific consumer solely to meet an
older smaller-memory benchmark.

## 5. Trust boundaries

Trust attaches to a proposition and its frozen evidence, not to a language,
agent, package, or actor.

- Proposal engines are untrusted.
- Exact constructors establish completeness of the emitted coordinate set but
  do not establish coherence.
- The canonical verifier establishes only its declared exact predicates.
- The evidence owner invokes identity/equivalence only after exact verification
  of the same frozen subject; the identity kernel declares its transformation
  scope but does not re-prove validity.
- Independent implementations remain separate when their independence is
  evidence.
- Operational telemetry has scientific, execution, resume, and standalone
  authority false.
- Writer, admission, release, and product state require separate reviewed
  boundaries.

Failures remain typed: invalid, incomplete, unsupported, unresolved,
resource-exhausted, and implementation failure are not mathematical
disproofs. A search miss is not a nonexistence certificate.

## 6. Python, Julia, and native backends

Python owns new orchestration, contracts, filesystem publication, environment
scrubbing, failure semantics, and evidence assembly. Julia remains where an
exact algebraic kernel, measured threaded kernel, independent implementation,
or historical compatibility boundary justifies it.

The native Clebsch--Gordan constructors, method-labelled candidate boundary,
ordinary closed-object verifier and scalar identity owner supply complete
`Rep(S3)`, `Rep(D11-order22)` and `Rep(A4)` controls. The fixed GAP trial
producer, protocol parser, launcher and remaining fixed reader are not current
execution owners. Its independent character/full-N replay remains at the
preserved qualification source; current complete consumers do not import it.
The reader retirement passes complete before/after qualification. General
based-ring mathematics and native representation constructors are unchanged.
GAP does not verify F/R, and A4's positive N/F/R does not supply complete
matrix identity. Original program digests are historical metadata, not current
source locks or executable authentication. General finite-group backend
adoption remains a separate capability question, not another fixed trial.
Historical source-bound diagnostic observations retain their producing code;
completed candidates and verification receipts use their existing public readers.

The retired fixed GH report producer does not own current external validation.
Its numerical parser, pseudo-unitary modular derivation and complete matching
helpers remain claim-scoped; the fixed report and original producing source
are historical. Current exact S/h comparison, whole-category verification and
external-error review keep their separate mathematical and admission boundaries.

For complete cyclic source/F correspondence, use the strict invariant-artifact
constructor with its qualified arithmetic choice, original presentation labels
and full emitted-byte comparison. The selected Z5 10/7 control reuses its
`relative_field` route without a new bridge API. A Corollary-5 source orbit has
its C*-category scope; it is not an unrestricted matrix-C7 certificate or a
selected-partition proof without the corresponding complete-parent joins.

Exact Z14 source completion lives in the existing
`CyclicNearGroupInvariantTarget.complete_z14_branch` native algebra owner.
One implementation replaces the fixed-branch predecessor. It derives both
signs, checks the full real linear system, certified linear consequences of
all thirteen norms, a Bezout-replayed univariate gcd, real embeddings,
actual conjugates and all 239 residuals. Unsupported elimination shapes are
unresolved, not empty solution claims. The fixed invariant-artifact CLI keeps
its exact `complete` branch/output scope while using this shared kernel. Its
obsolete fixed numerical `build` and summary-only `reopen` consumers are
retired, including their unnecessary exactification-module import. The strict
source reader and general numerical/exactification mathematics remain. A newly
solved branch still needs complete F construction and qualified verification.
The same owner exposes `screen_z14_branch`: both self-inverse-coordinate
signs, complete real Fourier/conjugation elimination and all thirteen norm
polynomials. An exclusion needs an exact contradiction certificate; survival
is unresolved, not a source solution. Screening and completion share the
checked degree-24/48 cyclotomic embedding and linear/norm implementation.
The [source-elimination report](reports/z14-source-elimination-and-partition-proof-join-2026-09-08.md)
separates symbolic probes, exact-root qualification and complete-category
claims. No new campaign, arithmetic backend or family solver framework follows.

The Cuntz constructor has one rho coefficient formula over ordinary QQBar or
checked paired arithmetic. Complete source parameters are matched once;
source and derived images are still checked exactly. Coordinate checks use
the shared exact image-equality predicate, including relative towers.
The invariant-artifact bridge supplies the selected base or extension embedding
to that predicate; it has no separate QQBar reconstruction/equality loop for
genuine extension coordinates.
The T-image formula combines its low-degree phases before touching each
fixed radical or b coefficient. A per-construction product table reuses only
an equal (factor index, exact phase) pair; paired arithmetic also checks the
phase image and both conjugate components on every hit. All monomial
occurrences, support, source/derived replay and Cuntz relations remain.
No phase-order assumption, persisted cache or partial-context reuse is added.
Compact Cuntz reduction treats equal coefficient IDs only as a fast path;
different IDs still require exact value comparison because a nested native
field need not provide mathematical hashing. Ordinary zero and scalar checks
now use that same complete sibling-contraction algorithm as grouped products,
instead of expanding all words to a common depth. The full-word cache leaves
the constructor; an independent bounded expansion oracle remains in its
tests. This is an exact quotient computation, not omission of a relation.
Its affected-consumer qualification and measured costs are tracked in status.
Matrix verification likewise
uses exact self-conjugacy for freshly generated unit zero/one entries, while
all nonunit inputs retain their independently checked conjugates.
Endomorphism and complete-category
verification remain separate required checks. This is process-local arithmetic,
not persisted state, a resume mechanism or a new backend.

The existing strict invariant-artifact entry points may receive an untrusted
process-local `proposed_coefficient_home` with relative-field arithmetic.
They still prove embedding injectivity, replay every actual source/conjugate
image and evaluate every original source equation. The constructor consumes
that checked arithmetic through its existing coefficient-image boundary; it
does not skip Cuntz relations or general category verification. No new Python
wire contract, artifact schema, saved accepted state or family-specific owner
is introduced. Ordinary source inputs retain their existing default route.
For the Cuntz square root, the checked base already contains delta: factor
its quadratic relation there and select the actual embedded factor. A linear
factor reuses the base itself; only a genuine extension creates another field.
All source and derived coefficient images remain checked.

Primitive-field embeddings are checked by exact minimal-polynomial
proportionality and equal degree. The ordinary matrix verifier independently
checks every supplied coefficient and conjugate through the shared exact
polynomial-image predicate. Constructing a QQBar image merely to compare it
to an already known value is not a required proof step. Field candidates
remain untrusted, and arithmetic recognition failure is never a category
refutation or permission to omit equations.
The matrix consumer asks that same coefficient owner to try a reduced base
and one quadratic sector before the general constructor. Every original
value and conjugate must fit by exact equality; no category grading is assumed.
The process-local matrix consumer can retain the native quadratic field over
that base, with its base embedding and selected generator in the existing
coefficient-home object. It separately checks base injectivity, extension
irreducibility/root, and every original image and conjugate. Homogeneous
coordinates use a base-field image predicate. Mixed coordinates first require
a faithful embedding and exact vanishing of the expected value's minimal
polynomial in the proposed field. Recursive certified ball evaluation and
FLINT root uniqueness then distinguish the actual embedded root from its
conjugates. Mere overlap is insufficient; no large QQBar compositum is rebuilt
just to compare the values. No equation is inferred from sector membership.
This option does not change other consumers' defaults or reuse saved verification state.
When absolute coordinates are needed, only the smaller generator fields are
simplified: splitting the second generator polynomial into even/odd powers
gives an exact affine change before the existing absolutization path.
The measured degree-48 reduction boundary limits only this optional proposal;
larger or unrecognized inputs retain the general exact route. Process-local
matrix arithmetic omits unused descriptor metadata, not mathematical checks.
An explicit process-local `CoefficientHome` can instead propose the matrix
arithmetic. The public native verifier still checks original N/F completeness
and rigidity, the faithful field embedding, every F value and actual conjugate,
and the same complete matrix equations. The shared coefficient owner can
recognize in a supplied short basis using numerical LLL followed by exact
image equality. A complete rational basis uses absolute degree even in a
relative tower; a smaller supplied span is also allowed as an untrusted
search aid. Each accepted coordinate still has an exact image in the checked
field. No subfield membership or completeness follows from a failed span
search. Scalar minimal polynomials remain over QQ.
Separate recognition and exact-check phases expose where a candidate spends
time. It reuses the existing quadratic-coordinate implementation and codec;
bounded misses prove no non-membership or category refutation.

The same coefficient owner exports and reloads a whole arithmetic proposal as
exact polynomial-tower coordinates: fields in base-first order, monic defining
polynomials, exact selected roots and complete recursive power-basis arrays
for the supplied values. It reuses the existing exact-scalar codec; there is
no second field implementation. The shared Python closed-object API/CLI accepts
these optional frozen bytes only for matrix inputs and binds them in the
existing contract-stage evidence closure as `coefficient-home-coordinates@v1`.
Field replay proves irreducibility and the embedding before constructing each
successor. The ordinary verifier then rechecks every actual input/conjugate
and every original category predicate. Missing or incorrect arithmetic data
is an execution nonresult, not a category refutation. Original input bytes,
complete predicate accounting and scalar behavior remain unchanged. No new
receipt schema, family verifier, hint framework or partial-state resume is
introduced; old completed receipts retain their historical read boundary.

The closed Z14 mechanical trial no longer has a dedicated target-binding,
plan, slot/resume or native process-driver layer. Its fixed inputs and
diagnostic outputs retain their historical producing revisions; they are not
live search or completed-category readers. The shared target and
numerical/exactification kernels remain for their actual consumers. The closed
Z5 calibration's plan, polar-proposal and evaluation readers now belong to
its frozen historical source, not the current checkout. Their six-file cluster
has no current caller. Its complete 48-slot replay preserves every miss,
duplicate and exact-source check; no fresh experimental pipeline replaces it.
Complete supplied sources use `autotqft.completion.cyclic_near_group`
and `autotqft.evidence.cyclic_near_group`, not a family-specific slot pipeline.
The retired fixed Z5 survivor-inventory producer has no replacement adapter.
Complete 48-slot historical runs remain replayable at the retained revision.
Python's current completed-category readers retain their original proof and
selection-denominator joins. These are distinct historical and mathematical
obligations, not reasons to retain obsolete inventory or slot-execution pipelines.

The claim-scoped cyclic near-group kernel now contains two additional solver
routes inside its existing exactification owner, not a second framework.
`cyclic_phase_b_seed` and `refine_cyclic_phase_seed` preserve the theorem-level
modulus/conjugation constraints while optimizing the unchanged full residual
target. `refine_linear_b_seed` derives the complete numerical affine space of
the equation-(3.3) Fourier/conjugation system and optimizes the same target in
that space. Exact cyclic-automorphism helpers in the existing invariant-target
owner provide a labelled-branch coverage map. These routes have proposal
authority only; the historical 144-slot plan is not reactivated by retaining
them. Select a still-open scientific input domain before a new solver trial,
using the existing exact-artifact and complete-category boundaries rather
than another campaign, checkpoint type or verifier path.

The same invariant-target owner holds the shared `reduce_odd_cyclic_branch`
for the qualified Z13/Z15 exact real affine/norm targets. It shares mathematical
linear elimination and certified norm consequences with Z14, while retaining
Z14's explicit even-order sign strata. The odd targets use a checked real quadratic
extension over their cyclotomic phase field and no nonzero self-inverse
coordinate. Every original residual and actual conjugate is transported;
certified norm-linear constraints are composed into a real affine substitution,
with the unchanged free coordinates as its inverse on the complete constraint
locus; zero additional constraints retain the identity substitution and every
free coordinate. All returned b, conjugate, norm and original-residual polynomials use
the reduced coordinates; no variable is divided out or assumed nonzero. The
process-local `norm_reduction` records this substitution and its original
constraints, or the checked norm contradiction, not a persisted solver state.
Degree-descending row reduction exposes both the linear consequence subspace
and any constant contradiction in one pass. Every nonempty result still has
its original-row coefficient certificate replayed; an empty consequence
space needs no second solve and does not establish existence. No norm,
multiplier, equation or coordinate-zero stratum is removed.
The reduction target itself is not a b solution or persisted search state.
`complete_z13_branch` still explicitly rejects other orders. The Z13 and Z15
source reductions use `SparsePoly.jl` for both source-ideal containments on
the real-coordinate locus and their six-quadratic Groebner criteria. They
share one reversible quartic-coordinate reconstruction. Z15 additionally
derives and certifies two real linear constraints from the full original,
conjugate and norm-multiple row space; its inverse affine projection retains
every zero stratum. Native LU selects a basis of original rows before RREF,
avoiding the full dependent-row reduction and a second transpose RREF.
Exact original-row certificates and both complete 626-input replays remain;
monic deduplication still precedes the linear algebra. This is mathematics in
the existing source owner, not a second family solver or a new
category-completion entrypoint.
That existing exact-arithmetic layer is now an explicit live dependency;
this does not promote the general solver or confer implementation independence.
Exact rational norms supply complete root supersets. Rigorous enclosures only
exclude candidates; exact degree accounting and coordinate annihilators prove
the retained roots and b/conjugate images without repeated binary QQBar
resultants. No approximate fit, variable division or partial resume is used.
For selected Z13 `p1-q12-c1`, `z13_source_field_coordinates` derives a
96-dimensional source subalgebra inside the original 192-dimensional rational
quotient. Selected Z15 `p1-q14-c1` instead uses the whole 128-dimensional
quotient: the 64 powers of `sqrt(15)*b[2]*c` and their products with `sqrt(15)`.
Both share the exact rational solve, independence check and full quotient
substitution replay; their field dimensions and actual-embedding conditions
remain distinct. The existing artifact owner treats these as untrusted
proposals. Z15 reuses the existing relative-field constructor with its native
quadratic tower; Z14 retains its old route. Faithful embedding, every actual
source/conjugate coordinate and all original equations remain mandatory.
Unsupported bases keep their general route. No new schema, arithmetic
framework or persisted solver state is introduced.
These source artifacts still precede full N/F construction and the qualified
category verifier; qualification status is owned by [status](../STATUS.md).

`recognize_b_approximation` proposes untrusted `QQBar` coordinates and recognition
metadata; it does not validate source equations or mint invariants.
`exactify_b_approximation` calls this same recognition owner, then the unchanged
complete exact invariant validator. The public residual API can materialize the whole
`1 + 3n + n^2` vector; the validator visits the same equations fail-fast, and
the complete Cuntz compiler forwards that inner progress. The strict persisted
artifact consumer performs that full replay once, then passes only the
immediately returned exact tuple to a private post-validation construction
worker. Ordinary compiler callers retain the public validating entry point;
there is no general skip-validation option. This removes one redundant
same-process replay at large order without weakening the persistence boundary.
An exact invariant remains compiler input rather than category evidence until
complete F construction and qualified matrix-pentagon verification return
positively.

Within complete-F construction, rho-orthogonality may group repeated exact
operand pairs and repeated coefficient multisets before their literal-zero
comparison. This is a local exact-arithmetic evaluation strategy: it preserves
every matched Cuntz-word contribution and does not create a second compiler,
verification route, checkpoint type, or authority boundary. Fixed-workload
exact differentials select such an optimization; elapsed time alone does not.

The private grouped evaluator can carry exact coefficients in a supplied
image while sharing one Cuntz word-reduction owner with ordinary QQBar.
The existing exact-invariant artifact consumer now offers opt-in relative-field
arithmetic to the same Cuntz constructor and complete source-orbit checker.
Base premises are checked first. The shared `CoefficientFields.is_faithful_embedding`
proves the full minimal polynomial over QQ, or recursively proves an exact
relative extension over its checked base. Every source coordinate and actual
conjugate must replay exactly in QQBar. Both arithmetic routes then
use one algebra-only loop for all `1 + 3n + n^2` source equations. The
conjugation equation being tested never supplies its own conjugate inputs.
The compiler reuses this same process-local coefficient home after validation;
original/derived compiler coordinates still undergo exact QQBar replay. The
ordinary QQBar route remains the default. No equation, artifact boundary or
category-verifier obligation is removed; there is no new general backend,
schema or persistent arithmetic state.
`encode_exact_invariant_artifact` only serializes untrusted exact inputs;
`build` also validates source equations. Recognition-only proposal composition
can use the encoder without a validity claim; strict persisted compilation
still crosses the full loader/validator. Reuse of an already completed result
instead requires equality of the entire mathematical input and reopening its
complete verification/identity/evidence chain. This does not validate a
different source tuple or resume partial compiler state. Matrix emission shares an
encoding for equal exact coefficients only within that invocation. Canonical
root order remains exact real/imaginary lexicographic order, using the native
exact comparison predicates rather than materializing algebraic parts.
The existing relative-field constructor shares exact factorization results for
identical minimal polynomials within one unchanged field and construction call.
It clears them at field extension; certified embedded-root selection remains
per input. This is not persistent caching or attempt resume.
Rho orthogonality and the range sum consume the optional coefficient image.
The range evaluates one coefficient signature at a time and interns exact
values before compact quotient reduction, avoiding one field value per word.
Within that one phase, checked scalar coefficient products share a local
table keyed by unordered operand identities in the fixed exact field.
Only scalar multiplication commutes: word order, conjugation, signature
multiplicities and all original predicates are unchanged. The table is not
returned to covariance or F construction and is never persisted. This trades
local memory for fewer repeated exact multiplications; it is not resume.

Meaningful private scopes separate the adjoint-owning orthogonality/range
phase from covariance. Covariance uses the same optional, already certified
coefficient image, retaining ordinary QQBar as the default without that image.
Both routes share word transformations and complete quotient-equality checks.
Actual source conjugates are mapped before arithmetic, not reconstructed with
a field's default conjugation. The validated constructor checks both
covariance families on every factor generator, then derives the whole family
by composition. This uses the already checked alpha action, complete U
unitarity/product table and rho orthogonality/range; none of those premises
is reduced. The relation evaluator defaults to all group elements for arbitrary
contexts; selecting elements alone certifies no group closure. For group order
n with k factor generators, the constructor counts 4nk direct covariance
relations and reports 4n^2 covered relations separately. No trust flag, new
proof object, partial resume or changed category output is introduced.
The qualified adjoint reduction checks every rho-image norm and one
Gram triangle, deriving the opposite triangle from the actual involution
`(x_i^* x_j)^* = x_j^* x_i`. The full range sum is still checked separately.
It reports direct and covered counts separately and adds no trusted input flag.
Whole-output and public-consumer qualification supports this reduction;
the running Z17 source is unchanged.
Alpha combines the word's low-degree phases before touching its high-degree coefficient; unitary
conjugation uses the checked weighted matrix-unit action. Complete fixed-input
operator differentials qualify these local substitutions. Covariance reports
one entry landmark and every returned relation; each 64 input terms and the
final term also update the existing non-counting, time-throttled observation.
These local arithmetic changes add no backend or compiler framework. Their
bounded evidence and full-context qualification remain distinct; see the
[scientific audit](reports/scientific-implementation-and-structural-cost-audit-2026-09-06.md).

The selected largest F block has a prefix-free pure-word left basis. Its
right paths use the already constructed rho prefixes after cancellation of
checked unitary factors. The opt-in path computes every coordinate directly
from the complete right-path coefficients, including zeros and their actual
conjugates. Reconstruction follows from finite-dimensional linear algebra:
the full Cuntz and inclusion-family checks imply right-path orthonormality;
prefix-free unit left words are orthonormal; equal dimension and full right-
support containment give a square matrix V with V*V = I, hence VV* = I.
The private span helper checks dimension and containment, not orthogonality;
it is used only after those upstream premises return. Arbitrary supplied
categories still undergo the complete matrix-verifier boundary.
The generic path retains explicit reconstruction. This removes repeated
coefficient products, not coordinates or proof obligations. The existing
progress denominator counts every coordinate and derived row, with a block
landmark explicitly reporting zero reconstruction products; derived and
explicit replay events are distinguished. No new field representation or
resume mechanism is introduced. F right-action observation reports both input
monomials and examined word pairs without changing the scientific denominator.
Current target qualification is recorded in status.

The Cuntz endomorphism replay counts directly evaluated predicates while
exposing long rho-orthogonality multiplication internally. The generator
derivation is non-counting observation, not additional literal equations.
Classification can update a non-counting active coordinate after each 64
matched contributions; unique exact products and coefficient signatures then
report their active/returned ordinals through the same exponential wall-time
throttle. The compact range reports both signature ordinal and cumulative
entry count against the actual input's complete denominators. The local
product table reports total requests, unique products and operand count on
return without advancing the scientific denominator. Short phases emit no
periodic noise, while a long phase
exposes its exact stage and completed inner work. These events have no verdict,
execution, resume, or artifact authority and do not substitute for exact
return.

Migration is proposition-scoped:

1. freeze an exact workload and scientific projection;
2. implement the candidate backend without changing the verifier claim;
3. compare exact outputs and complete accounting;
4. measure performance/resource behavior; and
5. switch only the qualified consumer.

Solver experiments precede verifier migration. Host-language replacement by
itself is neither a speedup nor scientific evidence. There is no current plan
for a large custom C/C++ critical path.

## 7. Long computation, progress, and resume

Known long tests run in frozen safe copies, normally inside visible `tmux`
sessions. Main remains the primary development/integration worktree; independent
development sessions use separate worktrees where required for ownership
isolation. One watcher observes one worker; it does not supervise or alter science.

Observability belongs inside the long phase:

- exact completed/total work units when a denominator is known;
- otherwise phase and stable internal state such as basis size, queue size,
  leading degree, or native protocol movement;
- paired entry/return events around potentially long opaque calls; and
- task-relative, exponentially backed-off reporting for multi-hour work.

Counted Cuntz stages own their observation pacing. An internal per-event hint
prevents the shared stderr encoder from throttling those observations again;
raw producers retain encoder-owned pacing. The hint is not serialized and
changes no scientific count or wire contract. A paced report still requires
the kernel to reach a callback; this is not a timer inside an opaque call.

The cyclic near-group exact validator additionally exposes its finite residual
denominator and announces each bounded `x` block before entering potentially
long algebraic-number arithmetic. This local observation does not persist or
resume partial residual, recognition, or compiler state.

No percent or ETA is emitted without a defensible denominator/history.

The claim-scoped scalar proposer has one native entrypoint for both one-shot
and persistent requests. Python owns request files, process lifetime, and
result assembly. Persistent stdout is control-only; native diagnostics and
typed stages go to the existing stderr log. One bounded response reader is
used whether observation is present, absent, or fails. Chunked log observation
retains counters and a bounded tail for unterminated native lines; those bytes
cannot create or consume a scientific response. There is no new supervisor,
receipt format, or source lock on historical completed artifacts.

An observed pre-response worker exit is an ordinary optional JSON diagnostic
beside raw stderr. There is no diagnostic hash identity, authority envelope,
schema validator or dedicated reopen API. The existing process owner supplies
the return code/signal; logging failure adds an exception note without masking
that failure or creating a batch, terminal or negative result. Existing files
are not overwritten. Completed attempt/DB readers never consume these logs;
the actual scientific archive boundaries and progress stream remain unchanged.

Resume is deliberately local. It may reuse only a whole independently closed
unit under identical scientific inputs, code/runtime binding, and validation
rules. Partial symbolic-solver state and interrupted compiler state are not
resume inputs. A completed database is outside attempt-resume policy.
For local work outside a batch scheduler, `tmux` supplies process durability;
the repository does not maintain a second generic durable-supervisor framework.
Batch numerical work follows the
[execution lifetime boundary](design/numerical-input.md#execution-lifetime-and-backend-choice):
the compute-side scheduler owns the driver and solvers. Agent/tool lifetime
and a monitoring connection never own or renew that job's right to continue.

Structured-ansatz category work closes and reopens one complete candidate
outcome at a time. No generic batch-persistence owner is retained; a selected
future campaign may account for those independently closed units without
turning its aggregate result, partial solver state, or a completed database
into a resume source.

## 8. Evidence and publication

Artifacts are immutable exact bytes with content references. A retained result
is published root-last:

1. write to a fresh staging directory;
2. validate every source, completion, verifier, and identity binding;
3. write the result last;
4. flush and atomically rename the root; and
5. reopen the public root through the same validation boundary.

Attempt resume never mutates a completed result. New evidence that invalidates
old code or data creates a successor claim; released historical bytes remain
read-only and explicitly scoped.

## 9. Validation architecture

Ordinary development runs G0/G1 only. The exact command inventory is
`scripts/development_gate_entry_inventory.json`; applicability is governed by
`scripts/validation_gate_policy.py`. Named G2--G6 work is selected by the
proposition being changed or released, never inferred from a path heuristic.
G5 has no universal command: a named milestone declares and runs its own exact
current evidence closure.

The ordinary gate retains one inexpensive complete scientific vertical plus
repository/kernel invariants. Heavy real computations run separately from a
frozen snapshot. A long test known from prior evidence must not be launched in
the main development worktree.

## 10. Realization, product, and knowledge boundaries

Realization consumes completed theory results through reviewed public
boundaries. The live owners above separate physical interpretation, model
definition, proposal, numerical planning/execution and frozen comparison.
Each interpretation and numerical method retains its qualified domain;
the independent examples and qualification controls remain claim-scoped.
Further capabilities are confirmed incrementally against concrete cases under
[ADR 0055](decisions/0055-category-to-lattice-research-and-incremental-ed-design.md).
Private theory helpers and mutable files in another worktree are outside that
consumer boundary. A suitable fixed category can support a study while theory
development continues; no whole-catalogue completion gate applies.

The knowledge base, external-source comparison, and product
planes are not on the immediate rapid-search critical path.
They consume only appropriately verified scientific
objects and preserve claim provenance, conflicts, invalidation, and release
scope. Current theory success does not activate public writer or product
state. No current-view or product-writer implementation is selected in the
current architecture. The unused fixed own-canon product-intake generator and
its exclusive test are also retired. Actual canon readers and enumeration
proofs remain, with no replacement product launcher. A later human-reviewed
product increment starts from the live retained-result boundary and implements
only its approved scope; it does not inherit a historical causal-package writer
or fixed intake contract by compatibility.

## 11. Architectural invariants

1. One current public owner per live stage.
2. No flat production owner, predecessor chain, or compatibility wrapper in
   the active graph.
3. No live cross-stage private call or `sys.path` mutation.
4. Complete exact data precedes a positive retained category claim.
5. Proposal method never becomes validity authority.
6. Verifier, identity, equivalence, novelty, admission, release, and product
   scopes remain distinct.
7. Historical evidence and completed databases are not rewritten.
8. Heavy computation remains isolated and observable without blocking
   development.
9. Performance changes require fixed scientific differentials.
10. Documentation must name the same current owners and priorities as code.
11. Claim-scoped code remains only for a named active proposition or selected
    independent evidence role; Git history and immutable artifacts, rather
    than duplicate current source, preserve completed obsolete experiments.
12. Repository usability is part of correctness: current science has direct
    documented entrypoints, and ordinary code search and validation are not
    dominated by inactive chronological implementations.

See [ADR 0053](decisions/0053-scientific-mainline-repository-contraction.md)
for the contraction completion conditions.
