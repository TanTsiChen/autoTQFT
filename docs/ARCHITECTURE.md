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
| `completion` | request/bundle accounting and deterministic materialization | complete one supported symmetry parameter into a process-local exact proposal batch |
| `verification` | complete-spec validation, shared scalar/matrix execution, and typed receipts | `closed_object.execute_closed_presentation`; freeze or reopen one complete presentation |
| `identity` | based-ring spine, gauge lattice, complete scalar SP2 and scoped cyclic source orbits | compute or validate identity at the declared scope for the same complete proof |
| `evidence` | canonical JSON, references, atomic files, and retained result | run or reopen one complete finite-symmetry result |
| `backends` | runtime adapters and scoped exact kernels | observe the configured exact runtime; evaluate explicitly supplied finite operator questions without assigning category or phase evidence |
| `lattice` | v2 model-definition interpretation, independent of the theory loop | `Geometry`/`expand_domain`, `LocalSpace`, `resolve_terms`, and unified `interpret` |
| `realization` | category input, lattice proposal, physical handoff, numerical study and frozen comparison | Public readers; separate proposal, numerical and comparison roles; `study_handoff` joins; complete and partial numerical consumers with independent execution |

The small `realization.category_input` consumer calls the public evidence
reader and inspector. It preserves complete data, construction parameters,
origin and claim scope without changing the theory owners or the physical
model language. The evidence owner exposes original v3 construction members;
`verification.scalar_spec` checks the complete-N fusion-label group predicate.
The exporter also calls the public `identity.spine` invertible-group and
adjoint/universal-grading queries on the complete retained N. These use the
theory owner's existing algorithms, with no full subring enumeration or F/R
calculation at export. The exporter supplies this mathematical context without inferring a
categorical or microscopic symmetry action. Its [development input](design/category-proposal-input.md)
does not infer a physical TQFT, implement a solver or create a new admission
boundary. `realization.tqft_interpretation` separately checks selected pointed-V4
positive-ribbon profiles: historical strict sign data, or exact fourth-root
F/R including nontrivial associators. Its self-dual scalar positive-cup profile
also derives dimensions, modular data and conditional genus, TEE and central
charge predictions with exact unitary/ribbon checks. Unsupported gauges or
scalar domains remain explicit nonpredictions. It derives conditional physical data
after public category verification; it owns no coherence verifier.
`category_handoff` connects actual category-program validations to a prepared
lattice task through public readers and existing writers, preserving all
recorded outcomes. Category validation exposes immediate same-run identity
feedback; the handoff owns no verifier or identity algorithm. Complete matrix,
F-only and external-native readers remain future consumer work.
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
`backends.operator_algebra` supplies finite tensor-operator equalities and real
linear coefficient solving. Its public `evaluate` boundary takes explicit local
matrices, ordered factors, relations and an optional coefficient span, with a
caller-supplied exact scalar parser. It has no category, lattice-family or
phase-decision dependency. The two optional verbs in `lattice_program` reuse
the existing confined worker and research writer; their retained queries bind
the kernel source. The [pilot interface](design/examples/operator-algebra-research-guide.md)
defines residuals, graded embeddings and computational limits. This does not
make an exact relation or a conserved quantity a proposal-admission condition.
`backends.symbolic` submits structured finite requests to the selected
`SymbolicScalars.jl`, `SymbolicOperators.jl` and `SymbolicPaulis.jl` kernels. The scalar field is
`Q(zeta8)` with the positive-real/positive-imaginary eighth-root embedding;
all parameter expressions cross as a closed syntax tree. Tensor basis and
grading conventions agree with the preserved Python constant-domain baseline.
`backends.julia_process.isolated_julia` runs frozen source under Seatbelt,
with a private pinned project, read-only installed dependencies, denied network
and child processes, disabled package caches and explicit resource budgets.
`realization.symbolic_input` lifts only selected term coefficients and obtains
all local actions, winding, geometry and ordered placements from the public
lattice interpreter. `realization.symbolic_program` prepares the fixed context,
serves the separate worker role, imports selected immutable tool versions and
binds structured requests to the existing scoped-check format. Lattice and
symbolic sessions share `lattice_research.ResearchRecords`; generated code stays
inside the confined Julia process and cannot become a host checker. The DSH
launcher uses a fresh symbolic profile/home and separate run accounting. See
the [symbolic design](design/symbolic-study.md).
`symbolic_program.lattice_research_resources` reopens optional research for
the existing lattice feedback resource input, preserving original candidate,
neutral model, symbolic subject and request joins. It supplies no numerical
gate or source-fidelity verdict. Numerical preparation and durable job
execution do not depend on this research role or its runtime.
The Pauli kernel accounts for the complete finite character family and signed
dependency basis. Exact minimization is separate: rational constant spectra and
affine spectra with a checked Cartesian multiplicity distribution have explicit
ground/gap results, including zero-coupling sign branches; other orderings stay
unresolved. `PauliAlgebra.jl` owns the native Hermitian phases, commutation and
signed generator reconstruction shared with the numerical interval counter's
explicit Julia qualification option. The numerical consumer still owns greedy
coefficient ordering, complete energy intervals and the perturbation norm bound.
Its Python default remains the constant-domain baseline; a separate measured
consumer decision is required before changing that default runtime.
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
`numerical_program.plan` owns individual instance/method choices and freezes
solver allocations. `run` executes that choice; `measure` reuses retained states
on explicitly selected prefix counts and supports; `compare_sizes` freezes an
explicit comparison and optional declared scaling assumptions. Failed attempts
and unresolved windows remain available for further independent research.
`spectral_window` owns complete/partial prefix evidence; `finite_size` owns
geometry comparison and conditional extrapolation. `observables` owns
parity-even local/pair projections and ordinary EE/ES, including ordered
supports and fermionic grading. Measurements bind original run evidence;
selecting a prefix never certifies a complete ground manifold.
The numerical foundations increment adds explicit coherent state selection,
ordered products/strings and common TEE, MES and conditional S/T measurements.
`topological_observables` owns finite entropy subtraction, multi-start MES,
three-cut interferometry, projection of an explicit microscopic action and
discrete parallel transport of ordered subspaces with endpoint identification.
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

`backends.exact_runtime` owns the v1 runtime body for current and claim-scoped
consumers. The duplicate flat runtime owner is removed without a forwarding
module. Fresh observations require the producing Python; recorded validation
preserves pinned-kernel checks but permits another host or Python patch.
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
The general equation producers use the existing internal already-paced hint
only after their own timed interval elapses. The serializer does not apply a
second backoff to those events; untimed observations retain adaptive pacing.
The hint has no serialized field, mathematical or recovery authority.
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
`N/F/R`, requires a positive verifier result, computes identity, writes all
closed artifacts to staging, validates them, and publishes the directory
atomically. It has no partial-result resume path.
This entrypoint is currently scalar and braided. New v3 results retain all
bytes in the existing proposal artifact inventory: the named input/request/
bundle/spec files plus content-addressed stratum, ruleset, construction and
origin files. One recorded-proposal validator serves generation and reopening.
There is one outer completion call per run and none on v3 reopen; small-family
constructors still have internal same-formula revalidation, a separate cut.
Reopen checks recorded provenance, complete subject, positive receipt and
identity bindings; it does not execute the recorded code or establish a fresh
or independent algebraic proof. The v3 schema reuses v2's scientific body;
its version and content-ID domain distinguish the mandatory artifact storage.
Missing v3 artifacts are an error, never an automatic reconstruction fallback.

Historical v2 results retain their original source-reconstruction check because
they did not save all those bytes. They and their schema are not rewritten.
The reader accepts both versions, and retained references use the actual
record's version. This is not a blanket current-code invalidation rule for
completed databases. Scalar and matrix identity profiles are not interchangeable.

The complete cyclic matrix entrypoint is
`autotqft.evidence.cyclic_near_group.run` (and `retain_completed`/`reopen`). Its completion owner
runs the existing full source/Cuntz constructor, its verification is the shared
closed-object owner, and its Python identity owner enumerates the finite
Corollary-5 source orbit. The existing method-labelled source, complete spec,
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

The constructor driver and its three cyclic Cuntz/invariant/target modules are
now explicitly owned native dependencies. Their source/complete-output controls
qualify this consumer, not every other function or family. The old Julia orbit
function remains the selected differential reference; ordinary cyclic identity
no longer starts Julia or repeats source equations.

The Z5-specific fresh verifier and verification-envelope writer are retired,
along with their native compilation-replay launcher. The old verification
module is now a historical reader/positive-parent exporter, not an alternate
fresh route. Export additionally joins the recorded positive receipt to the
actual complete kernel through the shared verifier owner; historical reading
neither reruns algebra nor pins today's source. The public cyclic result
supplies new complete parents to the
existing general C7 and selected-partition owners. Fresh matrix pairs now go
directly from the general executor to the existing handoff and archive owner;
the Z5-specific pair-envelope producer is retired. Historical pair reading
keeps its complete closure checks and shares the same C7 handoff. The fixed
historical archive registry remains unchanged. The same partition/archive
owner explicitly accepts `subject_schemas=("spec@v3",)` for modern matrix
parents, or the two existing subject schemas for a mixed historical/modern
pair. The selected profile set must also be supplied on reopening; profiles
are never inferred from payload shape or silently added to the old registry.
Recorded implementation validation and complete receipt/component/kernel
resolution belong to the shared closed-object owner, replacing the duplicate
archive implementation validator. They read recorded bytes, not today's code.
Scalar and matrix C7 share complete result assembly in the existing pair
executor and use the contract owner's `ReceiptEvidence` byte container. Their
native decisions, outcome mappings, proposition/route profiles and source
snapshots remain separate. The duplicate pair container and matrix assembler
are removed. Shared evidence has no pair authority: the matrix handoff still
checks the exact pair profile, full parent/family membership and recorded
kernel before scientific use. No live owner depends on this claim-scoped code.
Generic pair scheduling belongs to the existing category-v2 selected-partition
owner. The historical reader alone requires complete positive-root coverage of
one frozen survivor inventory before exporting its comparison subjects. The
separate Z5 planner and its forwarding/projection helpers are removed. Planning
preserves canonical anchors, full-graph consistency and exact terminal proof
requirements; it does not infer distinctness from a missing pair or run C7.
The matrix adapter has one fresh-process entry for input-byte binding,
invocation and receipt collection. Its two assurance modes remain distinct:
standalone replay rechecks the complete parents, while proved-parent replay
requires an exact positive-parent pair and still checks C7. Each mode keeps
its own receipt validation and one-use observation type. A half-specified
parent pair is rejected before file access or process launch. Independent
ring-map exhaustion and the engine-free unit-ideal replay are unchanged;
sharing their categorical compiler does not establish implementation independence.
No new pair schema, archive framework or default C7 mathematics is introduced;
this bounded consolidation does not complete whole-repository contraction.

The live exact Julia closure is intentionally narrow:

- `prototype/jl/scalar_closed_driver.jl` with `src/SpecIO.jl` and
  `src/ClosedScalar.jl` owns scalar based-ring, pentagon, and hexagon checks;
- `prototype/jl/scientific_closed_object_driver.jl` with `src/Verify.jl` and
  `src/CoefficientFields.jl` retains the general fusion/braided and matrix
  kernel used by the shared closed-object owner; this promotion is explicit
  dependency ownership, not qualification of every legacy refinement function;
- `prototype/jl/scalar_identity_driver.jl` with `src/ScalarIdentity.jl` owns
  exact scalar SP2 computation for explicit complete F-only and braided
  profiles, including ordered same-N batches without solver loading;
- `prototype/jl/scalar_independent_c6_driver.jl` with
  `src/AtlasFIndependent.jl` and `src/AtlasRIndependent.jl` owns the selected
  separate exact C6 replay used to qualify a closed scalar presentation;
- `src/Exact.jl`, `src/CanonicalIdentity.jl`,
  `src/IdentityDomainRegistry.jl`, and `src/CanonicalGaugeLattice.jl` are the
  shared exact identity substrate; and
- `scientific_exact_verifier_progress.jl` and
  `exact_runtime_probe.jl` expose verdict-inert progress/runtime observations.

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
category survivor now shares the live owner's public character-matrix and
canonical-lattice checks. This does not rerun category algebra or add a second
identity framework. The Atlas-F wrapper and standalone Julia launcher are
also retired. `identity.complete_scalar.compute_complete_scalar_fusion_identity`
accepts canonical complete N/F bytes after an upstream exact PROVED result for
those same bytes. It returns the existing F-level SP2 identity directly; it
does not invent braiding or duplicate the validity replay. Noncommutative
multiplicity-free rings and zero F support remain in scope. Python checks the
full based ring, support-restricted saturated lattice and envelope; the native
owner evaluates the exact orbit invariants. Independent C7 and reusable
normalized-context mathematics remain claim-scoped for distinct propositions.
The archive-survivor singleton and batch calls use that same live native
driver; their separate driver and `ScalarOrbitIdentity.jl` are retired without
compatibility wrappers. `ScalarIdentity.braided_orbit_batch` compares every
presentation's complete N, constructs one internal orbit context per group,
and evaluates every occurrence, including repeated identities. No caller-
supplied context, persistent cache or partial result prefix is accepted.
The existing single and batch wire formats remain unchanged. The transport
validates complete order and topology but returns untrusted
kernels; final document validation owns the complete Python identity checks
once per fresh occurrence, before any result handle escapes. Stored documents
retain recorded source provenance without reading current code; immediate
live-handle validation separately checks the current execution binding.
Neither read path reruns C4/C5 or native identity, and neither independently
recomputes the exact invariant values. There is no new receipt or cache layer.
Old candidate registry/runtime JSON retains its original source
bindings for frozen replay; those descriptors are not current dispatch tables.

The claim-scoped family-partition proposer uses one
`scientific_scalar_quotient_candidate_driver.jl` for the existing F and F/R
contracts. Python still owns covered-input resolution and archival handoff;
the native entrypoint uses the existing exact `GaugeClasses` classifier and
preserves every membership edge. Its output has no verdict or identity
authority. The two separate quotient replay consumers and Python C8
family-coverage owners remain. C8 uses one native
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
the existing contract owner's `ReceiptEvidence` byte container and component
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
Nonempty and empty declared-domain inputs now share
`solver_verifier_solution_domain.py`; the separate empty-domain module is
removed. One process-local byte container retains their actual schemas.
Empty-domain validation still requires its exact zero-proposal history,
positive F parent and separately identified emptiness candidate. Nonempty
coverage still requires every proposal disposition and its frozen positive
family; quotient references explicitly require that family profile. The
shared container grants neither coverage nor emptiness authority, and both
historical schemas and archive formats are unchanged.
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

The claim-scoped frozen rank-one/two, rank-three and rank-four cohorts use one
`BoundedCohortRunner` in
`prototype/causal_discovery_bounded_multi_n_runner_core.py`. The two existing
immutable rank3/rank4 manifests and all three data schemas remain distinct;
complete released-N readers share this executor, without duplicate manifest
generators or a rank-two private execution dependency.
Complete ordered F/R accounting,
archive reopening and atomic occurrence-preserving SP2 share one executor
with the original low-rank and two-manifest controls. Search, topology and
identity-batch bodies are methods of that executor, without a second generic
phase layer or error hierarchy. The captured production routes and separate
nonproduction test seams remain checked. Conservative whole-ring recovery and
the direct rank-four A1 scientific control consume this same N-only cohort
owner. The A1 control composes the general constructor, full-subcategory
enumerator, closed-object verifier, independent C6 and complete scalar
identity directly; no ring-specific production wrapper or proposal-archive
reconstructor remains. Its historical experimental closures retain their
producing revision, not a current replay API. There are no rank-specific
runner/manifest wrappers, new scheduler, or new resume format. Completed-result
reads validate recorded provenance, canonical unique source paths, full archives,
the result/freeze implementation join and Python identity evidence. They do not
require historical source files to match today's code or rerun native algebra.
Reexecuting an old producer still needs its producing source; read validation is
not such a reexecution, fresh qualification or resume. Fresh immediate validation
continues to require the current implementation binding. No completed result is
rewritten to acquire new provenance. Implementation-file cardinality is not a
scientific schema invariant. Validators do not mutate
executor state. No native mathematical kernel moved in this cut.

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

`autotqft.verification.closed_object` now owns Python execution and retained
receipts for scalar and multiplicity-bearing presentations. The former flat
executor and `verification.closed_scalar` are removed, without compatibility
wrappers. `scalar_only=True` selects the existing narrow braided-scalar kernel
and rejects other profiles/indexing; it never skips a predicate. The default
retains the existing general fusion/braided kernel. Each route snapshots only
its actual native closure. Current batch, child and campaign consumers use
the public shared kernel/plan helpers and the existing environment owner.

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
persisted intermediate state. Qualification status belongs in `STATUS.md`.
The former Cuntz replay-only Julia launcher is retired,
not wrapped. This does not enlarge the live scalar closure or route Z14 through
the Z5-only survivor adapter. The cyclic Corollary-5 source normal form is a
theorem-scoped identity component, not a replacement for its complete
parent-F/positive-verification join.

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
are recorded in [status](../STATUS.md#active-mainline-extraction-and-repository-contraction-status);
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
Schemas, fixtures, `kb/`, and generated data are not executable owners and
are audited separately.

The retained external-source architecture consists of source universes,
accepted source semantics, three-database union/policy/scope, the live
complete-N braided-commutativity obstruction, generic exact modular
comparison, and retained A1 theorem/convention review. The two unused A1
approval-document producers and their tests are retired as a complete unit;
their prior match consumers were already absent. The original schemas,
source records, complete A1 evidence and scientific references remain. A
recorded A1 implementation inventory is validated as historical data and its
declared bytes are authenticated at the producing commit, not against today's
filename list. Fresh attempt construction still binds the complete current
list; resume/replay still requires exact current-run equality. These distinct
checks share the existing campaign reader, without a second archive layer.
A selected theorem match must join the actual current complete endpoint and
all source/convention hypotheses; an old approval document is not that join.
The [retirement review](reports/a1-decision-producer-retirement-2026-09-09.md)
records the exact capability boundary. Unresolved source records remain
unresolved. No repository cut may turn an archived observation into source
truth, external-error disposition, novelty, release, or product authority.

Targeted source-assertion validation is another input to scientific checking,
not a third search coordinate or a parallel theory framework. The retained
claim-scoped FP checker and independent native replay support explicit record
selection in their existing integration entrypoint. A source-field result does
not enter the complete-category positive terminal. Do not restore retired
dossier/admission wrappers merely to execute these mathematical checks.

## 4. Proposal lanes and methods

Scientific coordinates and proposal mechanisms are orthogonal:

```text
coordinates: category | symmetry
methods: deterministic | LLM | GAP | literature-informed | human | other
```

A proposal method has no validity, identity, equivalence, novelty, release, or
writer authority. Every accepted slot enters the same complete materialization,
qualified verification, SP2, retention, and reopen boundary.

The rapid symmetry coordinate has three compact exact-construction owners:

- `search.pointed_quadratic` covers the V4 control and the finite
  `Z/2 x Z/4` domain; `search.pointed_quadratic_s2` owns the frozen
  held-out four-plus-four comparison and delegates every slot to the common
  vertical;
- `search.pointed_quadratic_z3_z3` adds only the exact odd-root parameter
  encoding around the same generic quadratic formulas and is a bounded
  feasibility control; and
- `search.braided_ty` and `search.metaplectic` own the dimension-general
  elementary-2 TY formulas and one fixed `so(5)_2` formula route,
  respectively.

These owners produce complete data, not search conclusions. Their current
finite parameter spaces are deterministic-floor-saturated controls and remain
outside broader campaigns. `Z/4 x Z/4` is not a live profile; its fixed
rank-16 objects are performance subjects for the existing identity kernel.

`ScalarIdentity.jl` is the sole Julia owner of current canonical based-ring
layout, saturated F and joint F/R lattice signatures, canonical coordinate
pullback, and registered SP2 minting. Claim-scoped `Spine.jl` retains only
distinct legacy catalogue/routing propositions. Fixed rank-16 improvements
stay inside the existing kernel and preserve exact output plus independent
Python replay; they do not create another identity or language framework.

The DeepSeek Harness proposal host (ADR 0054; `integrations/dsh/`) is the
tools-on model arm and the interactive exploration surface. Its live Python
owners are `autotqft.dshworker` (one worker per harness process over stdio
JSON-RPC), `autotqft.search.programs` (program manifests and verbs: the
constructor-backed `finite-symmetry`, `extension`, and `stacking`, the
proposal-only `rings`, `symmetry`, `gauging`, and `orbifold` whose `propose`
is the typed nonresult `unsupported`, and `free-exploration` with its
quarantined `propose_program`), and `autotqft.search.stacked_scalar` (the
Deligne-product constructor, bound into the finite-symmetry verifier route
set and the verified-category result schema). `autotqft.search.finite_symmetry_task` owns the frozen S1 request bytes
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

The claim-scoped finite-symmetry campaign aggregates independently retained
members through `autotqft.evidence.finite_symmetry.run_real`; it does not own
family formulas or duplicate the vertical. The standalone development control arm is a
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

The claim-scoped scalar/A1 proposal boundary has one owner,
`solver_verifier_proposal_adapters.py`: single-presentation F, per-F R,
finite-domain F/R and A1 construction retain the same request/bundle and exact
origin/evidence accounting. The former additive v2 owner and its duplicate
test file are retired, not wrapped. Existing causal consumers still separate
preparation from producer execution; neither acquires verifier or coverage
authority from this consolidation.

Normal-return projection and persistence use the existing batch archive owner,
`solver_verifier_normal_return_batch_archive_candidate.py`. Its `archive_batch`
accepts the adapter's complete retained batch directly. The separate v1/v2
bridge object and producer are gone; the historical bridge envelope remains
an unchanged wire artifact. One complete producer-specific replay precedes
publication and another checks the fresh physical reload. The archive reader
reconstructs every origin and checks the shared v1/v2 outcome, proposals,
certificates and frontiers. It does not trust a process-local factory, invoke
solver/verifier algebra, or apply current-source locks to completed archives.

The completed causal-attempt handle stores locators and display metadata,
not a reusable loaded state or a nested batch capability. Each intent read,
proposal-batch read, selection or verification reopens the three physical
roots. Within that transaction the batch is reconstructed once. Singleton
and multi-member verification share the existing batch executor; each
selected F or dependent R still receives its complete mathematical checks.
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

Exact Z14 source completion lives in the existing
`CyclicNearGroupInvariantTarget.complete_z14_branch` native algebra owner.
One implementation replaces the fixed-branch predecessor. It derives both
signs, checks the full real linear system, certified linear consequences of
all thirteen norms, a Bezout-replayed univariate gcd, real embeddings,
actual conjugates and all 239 residuals. Unsupported elimination shapes are
unresolved, not empty solution claims. The fixed invariant-artifact CLI keeps
its original branch/output scope while using this shared kernel. A newly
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
source and derived images are still checked exactly. Base-field coordinates
use the shared exact image-equality primitive, while genuine extension
coordinates retain exact evaluation. Endomorphism and complete-category
verification remain separate required checks. This is process-local arithmetic,
not persisted state, a resume mechanism or a new backend.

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
coordinates use a base-field image predicate; mixed coordinates retain exact
evaluation. No equation is inferred from sector membership. This option has
no persisted descriptor and does not change other consumers' defaults.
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
image equality. It reuses the existing quadratic-coordinate implementation;
misses prove nothing. This native argument adds no persisted hint format,
family-specific verifier or partial-state resume. The ordinary Python receipt
transport does not yet accept this proposal; full-consumer qualification
precedes that cutover.

The closed Z14 mechanical trial no longer has a dedicated target-binding,
plan, slot/resume or native process-driver layer. Its fixed inputs and
diagnostic outputs retain their historical producing revisions; they are not
live search or completed-category readers. The shared target, seed proposal,
numerical/exactification and seed-evaluation kernels remain for their actual
consumers. Complete supplied sources use `autotqft.completion.cyclic_near_group`
and `autotqft.evidence.cyclic_near_group`, not a family-specific slot pipeline.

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

The same invariant-target owner now holds Z13's exact real affine/norm
reduction and the full polynomial residual target. It shares mathematical
linear elimination and certified norm consequences with Z14, while retaining
Z14's explicit even-order sign strata. Z13 uses a checked real quadratic
extension over its cyclotomic phase field and no nonzero self-inverse
coordinate. Every original residual and actual conjugate is transported;
certified norm-linear constraints are composed into a real affine substitution,
with the unchanged free coordinates as its inverse on the complete constraint
locus. All returned b, conjugate, norm and original-residual polynomials use
the reduced coordinates; no variable is divided out or assumed nonzero. The
process-local `norm_reduction` records this substitution and its original
constraints, or the checked norm contradiction, not a persisted solver state.
The reduction target itself is not a b solution or persisted search state.
`complete_z13_branch` reuses `SparsePoly.jl` for both source-ideal containments
on the declared real-coordinate locus, the six-quadratic Groebner criterion
and a reversible quartic presentation.
That existing exact-arithmetic layer is now an explicit live dependency;
this does not promote the general solver or confer implementation independence.
Exact rational norms supply complete root supersets. Rigorous enclosures only
exclude candidates; exact degree accounting and coordinate annihilators prove
the retained roots and b/conjugate images without repeated binary QQBar
resultants. No approximate fit, variable division or partial resume is used.
For the selected `p1-q12-c1` base, `z13_source_field_coordinates` derives
rational power-basis coordinates directly inside that original quartic.
The exact rational matrix solve, quotient replay and irreducibility proof
replace high-degree relative-field factorization for this one base. The
existing artifact owner treats this as an untrusted field proposal: its
ordinary faithful-embedding, actual-coordinate and complete source-equation
checks still apply. Unsupported bases keep their existing route. No new
schema, arithmetic framework or persisted solver state is introduced.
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
Base premises are checked first. The field embedding must satisfy its defining
polynomial with the full minimal-polynomial degree, and every source coordinate
and actual conjugate must replay exactly in QQBar. Both arithmetic routes then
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
a field's default conjugation. Alpha combines the
word's low-degree phases before touching its high-degree coefficient; unitary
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

The Cuntz endomorphism replay also keeps its existing outer scientific
denominator while exposing long rho-orthogonality multiplication internally.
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
sessions. Core development stays in the main worktree. One watcher observes
one worker; a watcher does not supervise or alter science.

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
current architecture. A later human-reviewed product increment starts from
the live retained-result boundary and implements only its approved scope; it
does not inherit a historical causal-package writer by compatibility.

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
