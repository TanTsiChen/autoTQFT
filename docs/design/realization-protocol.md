# Category-to-lattice realization and evidence design

A realization study connects a theory, a proposed microscopic mechanism
and finite-system evidence. The Hamiltonian and physical constraints can
also be studied on their own. The [lattice contract](lattice-model-v2-release.md)
contains the physical problem. Expectations about a phase belong with
the theory and the subsequent comparison.

<details>
<summary><strong>Contents</strong></summary>

- [1. Confirmed requirements and provisional choices](#1-confirmed-requirements-and-provisional-choices)
- [2. The scientific unit](#2-the-scientific-unit)
- [3. Logical responsibilities and connections](#3-logical-responsibilities-and-connections)
  - [Handoffs and existing semantic owners](#handoffs-and-existing-semantic-owners)
  - [Agent roles and information boundaries](#agent-roles-and-information-boundaries)
  - [Independent entries and many-to-many relations](#independent-entries-and-many-to-many-relations)
- [4. Development boundary with theory](#4-development-boundary-with-theory)
  - [Verified external inputs for development](#verified-external-inputs-for-development)
  - [Theory information for lattice proposal](#theory-information-for-lattice-proposal)
- [5. Independence from desired outcomes](#5-independence-from-desired-outcomes)
- [6. Evidence and conclusions](#6-evidence-and-conclusions)
  - [Low-energy spectrum, geometry, and scaling](#low-energy-spectrum-geometry-and-scaling)
  - [Physical predictions and measurement routes](#physical-predictions-and-measurement-routes)
- [7. Lattice contract and staged numerical design](#7-lattice-contract-and-staged-numerical-design)
  - [Human and AI use of the same contract](#human-and-ai-use-of-the-same-contract)
  - [Derive contracts from calculation and validation needs](#derive-contracts-from-calculation-and-validation-needs)
  - [Verification staged by computational cost](#verification-staged-by-computational-cost)
  - [Method-specific issues already identified](#method-specific-issues-already-identified)
- [8. Mechanisms, construction routes, and feedback](#8-mechanisms-construction-routes-and-feedback)
  - [Construction capabilities and complementary outputs](#construction-capabilities-and-complementary-outputs)
  - [Mechanisms and their four connections](#mechanisms-and-their-four-connections)
  - [Search strategy as a research question](#search-strategy-as-a-research-question)
  - [Retained knowledge and qualification across routes](#retained-knowledge-and-qualification-across-routes)

</details>

| Starting point | Decision to make |
| --- | --- |
| Category proof or independently specified theory | [What is the target and which predictions can be tested?](#2-the-scientific-unit) |
| Proposed Hamiltonian | [Who prepares the physical input and who sees the target?](#agent-roles-and-information-boundaries) |
| Numerical result | [What do these measurements support or exclude?](#6-evidence-and-conclusions) |
| Revised mechanism | [What should the proposer investigate next?](#8-mechanisms-construction-routes-and-feedback) |

[ADR 0055](../decisions/0055-category-to-lattice-research-and-incremental-ed-design.md)
records the design decision. Use [project status](../../STATUS.md) for
implemented capabilities and the [roadmap](../ROADMAP.md) for work still
to be qualified.

## 1. Confirmed requirements and provisional choices

A target may come from verified category data or an independent source.
The [TQFT interpreter](categorical-refinement-profiles.md#direct-interpretation-of-the-given-braiding)
makes a deterministic decision about the presentation supplied to it.
The comparison agent assesses what the finite observations imply for the
target and alternatives. If an automatic prediction is unavailable, the
agent can use separately justified predictions and explain what remains
undetermined. Record the origin and scope of each prediction. Full-chain automation serves the
[scientific-progress objective](lattice-proposer.md#scientific-progress-and-expert-intervention):
reach and present valuable positive or adverse evidence and consequential choices
for human assessment and guidance. Execution continuity is a supporting capability.
Realization work can consume one suitable verified target while category
development continues. Independent ED and native finite DMRG are implemented;
their actual qualification scopes belong in status, not in this design.

The physical lattice contract and its ED/finite-DMRG consumers are delivered.
The shared workflow connects category input, lattice proposal, independently
planned numerical work and feedback through existing contracts. Use actual
operations, research results and consumer receiving to refine those interfaces.
Contributors may implement and
test several stages while preserving each module's responsibility and runtime
information boundary. Toric code and Z3 quantum double calibrate the chain.

The scientific chain connects LLM-guided symmetry proposal, necessary completion
and strict verification to actual lattice construction, independently selected
numerical assessment and both proposal feedback loops. It does not require a
new or previously unknown category. Known categories produced internally or
supplied through an explicitly external verified input path are valid inputs
when they satisfy the target's required profiles. Category proposals should
preserve as much useful construction information as is available for lattice
proposal, with exact facts and suggested mechanisms distinguished. Numerical
verification is staged by computational cost; it need not run the most
expensive applicable observations on every candidate.

General lattice models drive current framework development. The broader
[scientific scope](../SCIENTIFIC_METHODS.md#from-category-to-realization) also
retains coupled-wire constructions, continuum many-body models such as FQHE
candidates, and topological action presentations as complementary outputs.
Section 8 distinguishes their roles; preserving them does not require the
initial lattice contract profile to support every route.

The eventual database connects theory and numerical evidence to experimental
predictions and observations. That scientific output is confirmed; concrete
experimental execution is not this integration line's current deliverable.
Real-material studies and quantum-simulator studies require distinct physical
correspondences, as specified in
[Knowledge governance, Section 16](../KNOWLEDGE_BASE_AND_GOVERNANCE.md#16-experimental-connections-and-future-material-extension).
Material modeling through DFT combined with strong-correlation methods is a
later extension, outside the current version's design scope. For simulators,
distinguish analog/digital implementation from the actual experiment and its
claim: Hamiltonian physics, state preparation, and controlled dynamics or
operations are not interchangeable results.

Keep three choices separate. The scientific mainline connects verified targets
to physical candidates and tested realization claims. Construction routes
provide alternative ways to propose or derive those candidates. Numerical
methods provide capabilities for testing them. ED and finite DMRG are
numerical methods; neither is a class of physical realizations nor the complete
scientific objective. Evidence retention, method qualification, and search
accounting serve all routes.

| Confirmed requirement | Choice to confirm during development |
|---|---|
| Complete verified category data and explicit physical-interpretation status | Select the study's input and applicable physical profile; unresolved interpretation does not prevent exploratory construction research |
| Explicit model and independently checked implementation | Hamiltonian representation, compiler boundary, geometry, and basis |
| A structured authoritative physical definition with an English readable view, primarily used by AI for proposal and numerical handoff | Field/action grammar, serialization, authoring tools, validation rules, and reference conversion examples |
| Automated numerical consumption for a declared class of lattice inputs | Required consumer capabilities and interfaces, informed by existing ED/finite-DMRG implementations |
| A complete chain design using suitable verified categories, including known ones | First target and end-to-end example; novelty is evaluated separately |
| Preserve useful theory and construction information for lattice proposal | Consumer-selected data requests, lineage references, and graded realization seeds |
| Numerical verification staged by computational cost | Cost estimates, stage contents, calibrated screening, and continuation rules |
| Reliable finite-system solutions and observations | Applicable solver, state/space quality, spectral coverage, observable set, and extraction methods |
| Evidence independent of the desired answer | Information boundaries, error models, controls, and acceptance criteria |
| Preserved hypotheses, alternatives, failures, and feedback | Concrete record shapes, search policy, and presentation |
| Independent theory and realization development | Smallest adapter and package boundaries demonstrated by the first case |
| Complementary model and presentation routes remain in scope | First bounded branch study and its model-specific inputs and checks |
| Experiment-facing predictions and scoped experimental evidence are database outputs | Concrete measurement routes, system correspondence, and separately qualified experimental methods; material DFT/strong-correlation integration is deferred |

Agreement on the requirements does not accept every possible implementation.
For each substantive design choice, prepare a concrete proposal, the
scientific question it protects, and bounded evidence or a counterexample.
Review the choice together and record what was confirmed before treating it
as the implementation contract. Reversible exploratory probes may establish
that evidence; a passing probe does not by itself approve a general protocol.
Open choices stay visible rather than acquiring default values by omission.

## 2. The scientific unit

A realization study binds:

- a fixed verified category, the additional structures needed for its typed
  TQFT interpretation, conventions, identity scope, and supporting evidence;
- an explicit candidate Hamiltonian or family, microscopic constraints,
  parameters, geometry, boundaries, and sectors under examination;
- the low-energy realization hypothesis, its testable predictions and
  applicability scales, and competing explanations;
- numerical methods, required observations, uncertainties, and the
  scientific conclusions those observations could support;
- when an experimental connection is claimed, the actual system and task,
  model/state/operation correspondence, preparation, probe, readout, and
  separate experimental evidence or outstanding requirements; and
- the search and analysis history that selected this study.

A braided-category receipt alone does not establish every structure needed
by a physical target. Check the actual target's prerequisites. Global
category classification, external-database exhaustion, and public database
release are separate propositions, not prerequisites for one bounded study.
Exploratory construction research can start from complete N/F or N/F/R with
identity or physical interpretation unresolved. Keep these claims separate:
missing identity does not invalidate complete data, and physical predictions
require their own premises.

Use the existing target contract to make spatial dimension, standalone or
boundary status, bosonic or fermionic microscopic class, local transparent
sectors and spin structure where needed, unitarity, symmetry/enrichment,
orientation, anomaly, and invertible-sector scope explicit. Distinguish a
central-charge phase from a chosen lift. An exact nonunitary category remains
a mathematical result; exact coherence alone does not qualify it as a target
for ordinary Hermitian equilibrium lattice matter. Require only the additional
structures used by the selected claim, with missing prerequisites visible.

A parameter point is a legitimate initial question. Stability over a region
is a stronger subsequent claim; a proposer need not establish that region
before proposing the model. Spatial dimension, locality, Hermiticity,
symmetry, and platform restrictions are declared study constraints.

Construction input and realized output must remain distinct. A construction
whose output is a center or a doubled theory must state that transformation.
A boundary realization and a standalone model carry different dimensional
claims. Construction names or coverage tables cannot replace checked
applicability and the actual output-to-target relation.

## 3. Logical responsibilities and connections

The framework connects two propose-and-verify loops and their retained
knowledge. Category and symmetry proposals enter exact completion,
verification, and identity. Physical proposals enter model checks, numerical
characterization, and scoped assessment. Both loops can advance independently;
their connection is a checked target and an evidence-backed correspondence.
Experiment-facing studies extend these connections through their own
implementation or material-model evidence; their data retain a separate origin.

```mermaid
flowchart TD
    C["Category and symmetry proposal"] --> V["Exact completion, verification, identity"]
    V -. retained stage feedback .-> C
    V --> T["Typed target and prediction data"]
    T --> P["Construction and model proposal"]
    P --> H["Explicit model and finite instances"]
    H --> N["Numerical research; preset target answers withheld"]
    J["Numerical policy and mechanical checks"] --> N
    N --> O["Numerical extraction and scoped analysis"]
    H -. implementation and calibration .-> Q["Quantum-simulator study"]
    T -. conditional predictions .-> Q
    Q --> X["Experimental data and achieved quality"]
    M["Real-material study: future extension"] -. effective-model evidence .-> H
    T -. conditional predictions .-> M
    M --> X
    T --> A["Target comparison and realization assessment"]
    O -- frozen observations and quality --> A
    O -. read-only numerical feedback .-> P
    X --> A
    T --> B["Complementary model and presentation studies"]
    B -. explicit bridge .-> H
    B --> K["Retained claims, artifacts, and selection history"]
    V --> K
    A --> K
    K -. research questions .-> C
    K -. proposal feedback .-> P
    E["Mechanisms and controlled limits"] -.-> P
    E -. predictions for comparison .-> A
    O -. validity tests .-> E
    E --> K
```

These are logical responsibilities, not settled packages or one executable per
box. All stages retain the artifacts needed to check their claims; the diagram
shows selected connections rather than every storage operation. Numerical
planning and initial analysis receive no preset target answers. The numerical
role may form hypotheses from the Hamiltonian, general knowledge and its own
observations; hypotheses do not establish measured manifolds, spectral coverage
or agreement. Supplied category predictions remain with the proposer and the
separate comparison of frozen observations. Original informed records retain
their exposure and cannot be relabelled as blind research.
Section 8 specifies mechanism connections and the complementary routes.
The experimental branches describe scientific dependencies, not implemented
services. The material branch is a future connection only. A simulator study
states its actual task; the diagram does not turn every prepared state or
operation into evidence for a Hamiltonian phase.

### Handoffs and existing semantic owners

| Responsibility | Consumes and produces | Check at the boundary |
|---|---|---|
| Exact theory | Proposals become complete category artifacts, verified structures, and scoped identity evidence | Reuse the qualified exact verifier and public artifact reader; a proposal or partial table is not a verified target |
| Target interpretation | Verified artifacts plus the physical question become a `RealizationTargetSpec`, requested topological data, conventions, and hypotheses | Check actual prerequisites, request accounting, and missing data; no implicit category-to-TQFT cast |
| Construction and proposal | Target, constraints, optional seeds/mechanisms, and search history become a candidate model or construction result | Declare applicability, actual output-to-target relation, assumptions, guarantees, and remaining obligations |
| Model and finite instance | `HamiltonianAssemblySpec` and `HamiltonianSpec` plus parameters, size, geometry, boundaries, and sectors become a `HamiltonianInstantiationSpec` | Establish an explicit physical problem independently of solver encoding and expected phase |
| Compilation and conformance | The finite problem becomes a basis/operator implementation and a checked `CompiledHamiltonian` | Conformance checks address agreement with the model; solver residuals alone do not check this |
| Numerical experiment selection and execution | The numerical agent, or an explicitly selected deterministic policy, chooses instances and measurements using physical inputs, resources, prior observations and optional selected hypotheses | Bind each submitted experiment and its method settings; check applicability and quality, retain failures, and preserve the basis for subsequent choices without treating target predictions or lattice proposer rationale as measured evidence |
| Extraction and initial analysis | A separate numerical context turns raw data into `ObservableEstimate` records and scoped physical summaries | Preserve candidate low-energy manifolds, uncertainties, alternatives and missingness; freeze the analysis before target comparison |
| Target comparison and assessment | Frozen observations and quality join target predictions downstream through `ObservableComparisonSpec`, `AnalysisFamily` and `EvidenceAssessment` | Check conventions, discrimination and dependencies; the comparison agent cannot rewrite the numerical evidence or steer its ongoing analysis |
| Experimental connections: scientific requirements | Targets and models supply conditional predictions; simulator studies or future material studies supply their own correspondence, protocol, measurements, and scoped assessments | Apply the distinct paths in Knowledge governance, Section 16; numerical run/estimate contracts do not already define experimental artifacts |
| Research history and feedback | Artifacts and claims become retained relations, coverage views, and next questions | Preserve dependencies and selection denominators; reruns or new policies produce scoped successors |

The semantic owners are
[Theory and realization contracts, Sections 6--10](../THEORY_AND_REALIZATION_CONTRACTS.md),
[Claims and evidence, Sections 9--13](../SCIENTIFIC_CLAIMS_AND_EVIDENCE.md), and
[Knowledge governance, Sections 10 and 13--16](../KNOWLEDGE_BASE_AND_GOVERNANCE.md).
These names do not imply that every draft format already has a qualified
schema or writer. Several responsibilities may live in one small module. Reuse
them before creating a new lattice contract, registry, or authority envelope.

A first numerical experiment is inevitable; a module called `first_round` is
not a scientific requirement. A reproducible fixed batch is one possible
experiment. Its order must not determine whether general low-energy solvers,
retained-state measurements or further numerical questions are accessible.
The necessary freeze boundaries are the physical subject, each submitted
experiment, and the evidence/initial analysis supplied to target comparison.
Freezing those records does not require choosing the entire research strategy
before the numerical agent has examined the Hamiltonian or earlier results.
The [workflow audit](../reports/numerical-workflow-necessity-audit-2026-09-11.md)
distinguishes these requirements from the former fixed-study adapter, whose
[retirement](../reports/numerical-batch-retirement-2026-09-11.md) preserves the
independent experiment, measurement and size-analysis tools.

### Agent roles and information boundaries

For a blind study the numerical agent chooses calculations, evaluates
their accuracy and reports a physical assessment without the expected
answer. The comparison agent receives this assessment along with the
target. Both results inform the proposer's next decision. For example, if
a spectrum covers only one parity sector, compare a prediction in that
sector only when the relevant levels and gap were resolved. The total
degeneracy across both parities needs additional evidence. This is a
scientific requirement. [Tool coverage](../ROADMAP.md#topological-predictions-and-comparison)
is tracked separately.

The [three development sessions](../FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation)
are distinct from the scientific runtime below. Developers may know the target.
Full-chain development frames research questions, organizes F studies and
receives results; concrete sizes, method selection, solve scheduling and initial
analysis belong to isolated numerical roles using allowed physical inputs,
numerical policy/resources and eligible history. Selected hypotheses may be
supplied explicitly, preserving their current and historical exposure as
specified below. Numerical methods maintains general C/D capabilities;
full-chain development integrates shared-consumer changes. Frozen results with
their declared exposure enter subsequent target-aware comparison and feedback.

The scientific runtime uses multiple agents with separate contexts and
role-specific tools. Deterministic code validates handoffs, schedules eligible
work and checks contract compliance. There is no required scientific main
agent carrying every stage's context. An optional human-facing assistant can
help the operator inspect progress and review designs; its cross-stage context
must not be injected into a blind scientific session.

Long numerical execution has a separate
[compute-side lifetime boundary](numerical-input.md#execution-lifetime-and-backend-choice).
An agent submits and later observes work; its connection or inference service
does not keep accepted calculations or their declared numerical stages alive.

| Role | Permitted scientific input | Output and excluded authority |
| --- | --- | --- |
| Category proposal | Its declared theory inputs, search context and retained completion/verification/identity feedback within that method's information policy | Analyze results and revise, continue or stop a proposal/search direction; exact completion, verification and identity keep their program owners |
| Lattice proposal | Specified target and its supporting evidence, construction information, literature, constraints, frozen model/numerical checks and distinct target-aware analysis | Analyze feedback and revise, continue or stop a physical candidate or mechanism; candidate priorities/resource allocation remain an open ownership choice and do not confer numerical planning/analysis authority |
| Model checking and handoff | Physical definition and physical source needed for conformance | Mechanically checked physical input; explicit hypotheses and source lineage remain separate research inputs |
| Numerical planning/execution | Physical model, policy, resources and eligible history; optional selected hypotheses | A contract-conforming study and raw results/quality; hypothesis-guided requests never establish numerical coverage |
| Numerical analysis | Physical model, raw results and their quality, with actual input exposure | Frozen observables, scoped hypothesis-conditioned interpretations, candidate manifolds/gaps, competing explanations and limitations |
| Target comparison | Target and alternative hypotheses, frozen numerical results, quality and conventions | Separate assessments and proposal feedback; no numerical execution or upstream-write tool |

These are responsibility and access boundaries, not a demand to place an LLM
in every deterministic operation. Numerical execution can be ordinary code.
An initial design can use four agent roles: category proposal, lattice proposal,
numerical work, and separate comparison. Numerical planning, program
management and initial analysis can belong to one numerical agent; specialist
separation is optional. Category-chain dispatch needs another agent only where
qualified deterministic dispatch cannot handle a meaningful research decision.
Neither an extra agent nor a main agent is required for ordinary scheduling.

The current full-chain design starts from LLM-guided symmetry/structured
proposals, necessary completion and exact candidate verification. Complete
rank/ring enumeration is a separate project workstream, outside this design's
deliverables. Its agent organization, general solver and coverage machinery
are not implementation prerequisites here. This preserves the separation in
[ADR 0051](../decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md)
without undertaking an enumeration-system design in the realization line.

Completeness of a candidate's required data and verification is mandatory;
exhaustiveness over the search space is a different claim. Complete missing
entries for the requested profile, verify the supplied entries as well, and
perform the applicable identity/equivalence checks. Unresolved completion or
verification remains an explicit nonresult and returns to proposal feedback;
it does not block development using other suitable verified inputs.

An algorithm-research capability may address bottlenecks in this actual
candidate-to-result path: necessary completion, exact verification,
arithmetic/representation, justified reuse and diagnostic quality. Method
changes carry an applicable domain, correctness evidence and measured costs;
qualified verification and evidence owners retain their authority. R4 informs
the need for method research without supplying a required workflow or a gate
for this chain. Whether a dedicated agent or a separate computational-agent
task provides this capability remains an implementation choice.

Both proposers close their own adaptive research loop. The category proposer
examines completion failures, scoped exact counterexamples, verified results,
identity matches and operational nonresults, then adjusts its inputs, ansatz
or search direction. An unresolved completion or resource limit is not category
nonexistence; a duplicate identity is not an invalid category. The lattice
proposer examines definition/conformance results, achieved numerical quality,
frozen numerical observations and separately labelled comparisons, then
revises the Hamiltonian, parameters or mechanism, continues the candidate or
stops investing in it. That decision is a research action, not a new validation
verdict or scientific DB-admission decision.

Feedback must identify the candidate/version, originating stage, actual outcome,
evidence and diagnostics, and their scope and limitations. Keep the verifier or
numerical facts, the target-aware interpretation and the proposer's own response
distinguishable. Reuse existing result/evidence and proposal-history records;
no new feedback schema is required for this design. Retain the reason for a
revision or stop and its evidence links, including unsuccessful attempts.

Frozen numerical outputs and separate comparison return read-only to the lattice
proposer. New numerical contexts and their continuations withhold preset target
answers under the [physical-input boundary](numerical-input.md#separate-numerical-session).
There is no target-disclosure override. Original inputs, exposure and analyses
remain immutable. A successor Hamiltonian goes through fresh independent checks.
Numerical method selection, execution and initial analysis stay with the
numerical role. Both category proposer and lattice proposer may analyze feedback
without editing the evidence or rules that produced it.

Candidate selection and allocation are distinct from numerical method and
analysis selection. A proposer may suggest which physical candidate or parameter
point to examine, or request further size evidence after reading frozen feedback.
The numerical side owns pilot spectra, full versus iterative diagonalization,
eigenpair/window expansion, size and geometry selection, resource estimates,
convergence/coverage checks and finite-size analysis under its declared policy.
It can advance within an authorized campaign without a proposer round trip.
Candidate priorities or resource grants do not confer control of those decisions.

A request to continue is a research intent, not an executable numerical plan.
The checked handoff conveys the physical candidate and eligible original
numerical history. An optional explicit research packet supplies
only the selected question and resources. The numerical side accepts, reformulates
or defers the question under its allocation, retaining its decision and reason.
New tasks and continuations withhold preset target answers; informed or
undeclared historical exposure cannot be relabelled blind or admitted through
a disclosure override. Requested q, k and precision remain research
choices, never measured degeneracies or permission to ignore adverse data.

After a result freezes, continuation retains it unchanged and records the
subsequent research separately, reusing compatible ordinary state files.
Retain all numerical outcomes and the origin of
the continuation request in the appropriate provenance view. Target-informed
selection of a follow-up does not become independent confirmatory evidence just
because its new computation is separately executed. The numerical side retains competing
interpretations and inadequate or unavailable results. A changed Hamiltonian
is a new physical version, not another size point of an unchanged-model fit.

This ownership is normative. A proposer decision expresses research intent;
full-chain prepares eligible physical inputs, conditions, question/resources
and original numerical evidence under the [input contract](numerical-input.md).
It does not import the proposer's full context or select the numerical plan.
Fresh research uses ordinary files and independent numerical operations;
original Study readers and admitted jobs retain their separate recovery scope.

A numerical agent that writes or modifies a program cannot qualify it by its
own assessment. Reuse independently checked compiler/actions, numerical controls
and quality tests; proposed solver or estimator changes remain unqualified until
the required checks pass. This is an assurance boundary, not a requirement for
another voting LLM.

Reuse `HamiltonianInstantiationSpec`, `NumericalCampaignSpec`,
`ReproducibilityPolicy` and the existing observation/quality contracts. The
numerical policy should make admissible methods, instance selection, sector
checks, spectral coverage, quality criteria, observable applicability, adaptive
branches and stopping conditions mechanically checkable. An agent chooses
within that policy or returns an explicit unsupported/unresolved outcome; it
does not invent favorable criteria after seeing data. Policy changes and
subsequent numerical runs retain separate provenance.

An explicitly requested blind control is an access property, not a prompt
instruction. Such controls must not inherit a target-aware transcript, shared memory, skills, workspace,
search index, environment paths or unrestricted artifact reader. Use fresh
role-scoped sessions and authorized artifact views. A task router can retain
opaque correspondence IDs without exposing their target mapping to those
sessions. Do not compose target and numerical tools into one union allowlist.

The handoff must inspect labels, paths and free metadata as well as explicit
target fields. In the current v2 edge-qubit example, `source_map` points to a
filename containing `toric-code`; excluding a separate category JSON alone
would therefore fail. Keep provenance in a separate restricted view, omit
nonphysical metadata and transport revealing identifiers consistently where
necessary. Check that this preserves the full physical action, parameters,
boundary and basis conventions. The human/proposer contract remains unchanged;
this is a consumer-view boundary, not a new physical-model language.

The [physical input exporter](numerical-input.md) implements that v2 data
transformation. Numerical-consumer integration checks can call it and then
invoke the existing numerical implementation, while keeping applicability,
computation and quality checks in the numerical module. A developer may work
across these modules; that does not combine their authority or their runtime
information access. Data transformation, numerical conformance and agent-access
isolation have separate qualification results.

Qualification tests access to undeclared files, indirect references, shared
skills/logs and forbidden tools. Holding the physical model fixed while changing
only a supplied hypothesis preserves its Hamiltonian action and raw data;
the explicit research binding changes. Freeze each study before comparison and
retain historical input exposure. The separate
[numerical session](numerical-input.md#separate-numerical-session) and
[frozen comparison handoff](lattice-proposer.md#frozen-comparison-and-proposer-continuation)
implement a bounded catalogue/tool boundary. A deployment must qualify that
boundary; it does not erase general prior knowledge or retroactively certify
historical blindness.

A new numerical analysis may use frozen raw data and its original summary,
but it creates a separate analysis with the target exposure recorded. It does
not replace the original fit, erase alternatives or turn reused data into fresh
confirmation. Requests for more evidence do not modify an active numerical run;
any subsequent study has a new input and selection history, and still satisfies
the numerical access boundary.

Research-record retention and scientific admission are different operations.
Record proposals, numerical attempts, failures and unresolved results under
their actual status through the existing writers. The proposer cannot suppress
an inconvenient attempt or decide that a candidate realizes a target. Numerical
quality and numerical results, separate comparison and exact prerequisites
provide material for later scientific assessment. Mechanical checks can establish
artifact integrity, completeness, calculation provenance and specified numerical
diagnostics; they do not establish that finite-size evidence is scientifically
sufficient for a TQFT claim. That assessment, including evidence strength,
convergence/scaling adequacy, competitors and cross-observable consistency, is a
separate research and optimization workstream after the numerical path is in
place. Do not freeze a universal score, binary admission threshold or an
automatic scientific verdict in this integration increment. Preserve reasoned
analyses with their scope and uncertainty in the meantime. Stronger scientific
admission/publication policy remains open; it is not the proposer's decision.

### Independent entries and many-to-many relations

A study can start from a supplied verified target, a fully specified model,
or a complementary construction. Numerical execution accepts a specified
lattice problem without a target category and retains useful observations.
Comparison can be added later, with its post-hoc origin recorded. Numerical
data may also motivate new category candidates; those candidates still enter
the exact theory loop and remain only compatible interpretations until the
identification claim has adequate evidence.

Experimental observations can likewise enter without an assigned category.
Retain the actual system and experiment, the applicable physical predictions,
and competing interpretations. A numerical fit or a proposed material/model
map remains an assessed correspondence, not an exact category identification.

One target can have several models and construction routes. One model family
can have different phase hypotheses in different parameter regions. Several
mechanisms and analyses can coexist. Correspondences therefore bind a target,
model, parameter and geometry scope, evidence, and unresolved alternatives;
they are not a permanent category label on a model family.

Construction seeds and lineage can cross the theory boundary as immutable
inputs. Preserve useful available information rather than reducing a category
handoff to an anonymous identity or modular fingerprint. Algebraic or affine
symmetry used in category generation, categorical symmetry, microscopic
Hamiltonian symmetry, and an action used in
a numerical representation are distinct objects. Record any map between them;
do not inherit a physical symmetry from a shared name.

## 4. Development boundary with theory

Develop full-chain integration from the qualified shared main baseline in a
separate worktree when ownership isolation requires it, without changing
concurrent theory or numerical worktrees. Consume completed immutable
theory results through a reviewed public
reading and validation boundary. Bind the actual category bytes, required
profile claims, conventions, identity evidence, and producing revision.
Preserve the distinction between complete N/F and complete N/F/R, the verifier's
domain/proposition and the applicable identity/equivalence scope. Missing
braiding or other physical premises remain missing; neither completeness type
alone authorizes an unrestricted physical TQFT interpretation.
Choose a compatible reader explicitly; a content hash binds bytes but does
not establish their mathematical meaning.

Keep target interpretation and lattice-facing transformations on the consumer
side. Numerical methods may propose and implement justified public-interface
or physical-representation improvements with applicability and validation.
Full-chain coordinates acceptance; changes affecting category meaning require
theory co-review under the [contract-evolution boundary](../FULLCHAIN_PARALLEL_WORK.md#public-contract-evolution).
An ownership boundary is not a permanent contract freeze. Do not depend on
private theory helpers, a mutable internal object
layout, or another worktree's live source and output files. Reuse the theory
verifier and identity contracts instead of duplicating their logic.

Advance input snapshots and reader versions deliberately, with compatibility
evidence for the selected study. Preserve old inputs and conclusions when an
update changes their interpretation. Keep writable run roots and mutable
runtime state separate. Long computations follow the existing frozen-source
run policy.

Theory evidence and numerical evidence retain separate ownership.
Correspondences cite the tested target or compatible alternatives and their
evidence; they do not force a unique category identity or alter a theory
record's exact grade. A joint view can assemble both sides without requiring
one shared internal schema or release schedule.

### Verified external inputs for development

A small collection of known verified external targets can exercise the full
chain while category production develops independently. Complete supplied
presentations, or complete outputs of applicable known constructions, must
cross the required exact verification boundary. This is different from
searching for missing F/R data. A fusion ring, a label, or self-consistent
modular data alone does not become a verified category target.

Expose eligible entries through the same public immutable reading boundary,
including source origin, category evidence, the required TQFT profiles,
conventions, useful lineage/seeds, and explicit missing information. Reuse
existing identity evidence and state its scope; do not require a global
catalogue quotient before studying one target. A source-specific production
receipt must not be fabricated for an imported entry.

This collection serves realization development and is separate from
source-blind proposal benchmarks, novelty measurement, and public database
release. It need not close any external database. The current
[category reader](../../prototype/autotqft/realization/category_input.py)
and [task preparer](../../prototype/autotqft/realization/lattice_task.py)
accept retained construction results and original complete positive proof
archives. The latter need no invented constructor, source-blind search history
or completed identity. Choose the study's inputs through these existing
boundaries; a new collection service or adapter is not required. The historical
[scientific audit](../reports/realization-scientific-correctness-and-target-bootstrap-audit-2026-09-04.md#a-verified-external-target-collection-is-a-sound-development-input)
records then-available verification, source-data limits, and cost evidence.

### Theory information for lattice proposal

The narrow development dependency is compatible with a rich scientific
handoff. Category and symmetry proposal/completion paths should preserve
available information useful to construction, not only terminal identity.
This retains the purpose of
[ADR 0019, D3 and D6](../decisions/0019-dual-discovery-coordinates-and-symmetry-lineage.md)
and the existing [realization seed](symmetry-native-proposal-lane.md#realization-seed).

| Information to expose when available | Use by lattice proposal | Required distinction |
|---|---|---|
| Verified category data, structures, and exact topological predictions | Determine the actual target, admissible constructions, and proposed discriminators | Retain conventions, required profiles, availability, ambiguity, and exact evidence references |
| Construction lineage and parameters: group/root data, levels, global forms, cocycles, gradings, representation labels, and construction operations | Recover microscopic building blocks and reasons to try particular routes | These are source-specific structures; algebraic symmetry is not automatically microscopic symmetry |
| Presentation relations such as current algebra, conformal embedding/coset, center, gauging, or condensation data | Supply candidate wire, lattice, or action constructions | Preserve the actual maps and their checked premises; a category identity collision does not transfer richer TQFT data or every seed |
| Realization seeds, controlled limits, possible couplings, and mechanism predictions/falsifiers | Propose explicit models and economical tests | Tag proposed, conditional, and exact subclaims separately; none replaces numerical observations |
| Applicability restrictions and unresolved information | Avoid impossible interpretations and request useful follow-up theory work | A missing datum, unavailable route, or untested assumption is explicit and scoped |

The implemented [category input](category-proposal-input.md) exposes the complete
presentation, typed construction context and scoped recorded evidence. Prepared
tasks bind the available original members in `construction-context.json`; that
index identifies readable resources, not an additional proof or a promise that
every nested reference is present. The lattice worker's `category_data` and
resource reads expose selected blocks and recorded construction information
without placing every coefficient in the initial model context. Keep the full
data available and preserve supplied lineages with their original provenance;
do not synthesize missing maps from a family name or require another manifest.

Preserve and expose useful available information; request additional expensive
data according to the selected construction or observation need. Optional
enrichment must not become a demand to complete every presentation or discover
a novel category before testing the contract. Distinguish missing prerequisites
of a selected route from optional guidance. This is a consumer requirement,
not authorization to couple to private theory code or change its exact verifier.

## 5. Independence from desired outcomes

Numerical research works without supplied target topological answers,
expected multiplicities or benchmark solutions. General knowledge and hypotheses
formed by the numerical role from its physical input and observations are
permitted; evaluator answers are not a research-packet option.
The category predicts conditional TQFT quantities, not microscopic gap scales or
finite-size crossover lengths. Requested q, requested k, returned states and
supported ordered-spectrum coverage are distinct. Numerical quality rules do
not depend on obtaining the target. The same recorded evidence can support,
disfavor or leave unresolved the original target and alternatives; no mismatch
alone identifies another TQFT. Qualify useful blind research and the distinct
target-aware consumer. Historical informed controls preserve their original
exposure and scientific scope; they do not authorize an informed production
route or establish general autonomous capability.

Before confirmatory use, fix the hypothesis set, analysis choices, quality
conditions, comparison rules, and stopping criteria. Preserve amendments and
exploratory analyses. Data used to tune a proposal or analysis do not become
independent confirmation merely because the final configuration is frozen.
Use the existing [selection-provenance requirements](../THEORY_AND_REALIZATION_CONTRACTS.md#10-search-selection-provenance).

Numerical sizes, diagnostics and adaptive follow-up follow the physical model,
explicit research questions, available evidence and numerical allocation.
The role's physical hypotheses may inform requests but cannot fix a measured
gap, justify a favorable fit or discard a disagreement. In separate comparison,
each target hypothesis uses the same assessment axes,
with separate comparison rows, assumptions and declared origin. Post-hoc
alternatives do not replace the original target's performance record.

In particular:

- justify the computed low-energy subspace independently of the expected
  degeneracy; requesting a target-sized eigenspace does not measure its size;
- retain raw observations before target matching and keep numerical-quality
  diagnostics distinct from agreement with target predictions;
- account for relevant sector, vacuum, phase, relabeling, and orientation
  ambiguities without selecting whichever answer matches best;
- retain alternative analyses and competing explanations, including outcomes
  outside the tested hypothesis set; and
- preserve failed proposals, operational failures, mismatches, and unresolved
  attempts with the denominator and selection policy used for any comparison.

Protocol families may depend on model class, geometry, and observable
applicability. A blind study excludes supplied target answers while retaining
general mathematical and numerical knowledge. An originally informed historical
study records that exposure instead of claiming blindness. Neither a universal observable battery nor an
exhaustive catalogue is required. The tested alternatives must be scientifically
motivated and visible; a narrowly chosen comparison set cannot establish
broader identification.

## 6. Evidence and conclusions

Use the existing numerical assessment axes in
[Core model](../CORE_MODEL.md#22-outcome-schemes), with implementation
conformance and execution status kept separate.

| Axis | Question |
|---|---|
| Direction | Do the observations support, disfavor, or give mixed evidence about the target? |
| Discrimination | Which tested hypotheses remain compatible, and what cannot be distinguished? |
| Robustness | Does the conclusion survive the registered reasonable analyses within their scopes? |
| Data adequacy | Are the data valid and sufficient for this protocol and conclusion? |

Distinguish finite-observable compatibility, evidence for a thermodynamic
gap, intrinsic topological order, target discrimination, and stability over a
parameter region. Each can have a different evidential outcome. An exact
construction theorem is a separate exact claim with checked premises.

Strong numerical support requires affirmative, discriminating evidence and
adequate numerical control. Matching a few quantities or finding no mismatch
is insufficient. State what a scoped falsification excludes: a prediction,
parameter point, region, or mechanism under particular assumptions. Solver
failure or inaccessible sizes do not refute a physical realization.

Finite-size deviations require an applicable prediction and correction model;
an arbitrary small cluster need not equal an asymptotic TQFT. Insufficient
data, unresolved alternatives, and an unknown phase are valid results. A
failed target comparison need not identify the actual phase.

Support for another legitimate TQFT is a positive scientific output. It
requires a checked mathematical target and affirmative numerical evidence for
that interpretation under its own prerequisites. A target mismatch or the
best score in a finite collection is insufficient. Preserve gapless and
symmetry-breaking explanations; a topological sector coexisting with gapless
modes does not establish that a pure TQFT describes the entire infrared theory.

Use the existing hypothesis snapshots and comparison/evidence contracts to
retain compatible alternatives, untested possibilities, and useful
discriminating follow-up. An alternative suggested by the observations has an
exploratory origin. Validate its mathematical interpretation and seek fresh
discriminating observations where feasible; otherwise retain the limit of
reusing the same data. A numerical reconstruction lacking a complete verified
category remains a proposal to the theory loop.

Modular data remain useful but do not uniquely determine every category.
Preserve unresolved distinctions when the chosen observations cannot separate
them; an exactly verified reconstruction is still only one compatible
candidate unless the identification claim has additional evidence.
See [Mignard and Schauenburg, arXiv:1708.02796v2](https://arxiv.org/abs/1708.02796v2),
Lemma 3.1 and Corollary 4.2.
`scientific-ref:Mignard_Schauenburg_modular_data_incomplete@arxiv_1708_02796v2`

The [scientific audit](../reports/realization-scientific-correctness-and-target-bootstrap-audit-2026-09-04.md#what-finite-size-observations-can-establish)
also gives counterexamples to identifying topological order from degeneracy
or an entropy constant alone. Observation applicability and discrimination
must be reviewed before using either as an acceptance gate.

### Low-energy spectrum, geometry, and scaling

For an equilibrium gapped-phase claim, start the evidence design with the
candidate low-energy manifold, its separation from excitations, and their
size/geometry dependence. These responsibilities already occur in the early
realization protocol and hu's spectrum/GSD campaign design. They must not be
displaced by an entropy or modular-matrix handoff example.

For ordered energies and a candidate manifold of dimension q, distinguish

```math
\delta_q(L)=E_q(L)-E_1(L),\qquad
\Delta_q(L)=E_{q+1}(L)-E_q(L).
```

The [numerical research contract](first-round-numerical-protocol.md) defines
finite-problem preflight, eigensystem quality, spectral-prefix evidence, local
projections/correlations, ordinary EE/ES and comparable size analysis. The
numerical agent selects these experiments and measurements through independent
worker tools. TEE/modular/chiral prerequisites describe evidence requirements;
they do not impose a fixed research sequence. A diagnostic allocation ratio
is not a phase or GSD criterion. The physical contract and target-aware
predictions remain separate.

Establish which levels and sectors are actually covered, with numerical
uncertainties. Infer candidate manifolds from those data before comparing q
to a target prediction; expected degeneracy cannot establish q or force a
manifold assignment.
A positive finite-cluster separation is common even outside gapped phases.
Assess whether splitting becomes small relative to the isolation gap and
whether size dependence supports a nonzero bulk gap, within the available
scales and correction models. Finite-size scaling supplies evidence, not a
general proof of a thermodynamic gap. Degeneracy alone also needs tests
against symmetry breaking, accidental crossings, and other alternatives.

For a bosonic UMTC target on a closed orientable genus-g surface without
punctures, the topological state-space dimension is

```math
q_g=\sum_a (S_{0a})^{2-2g}
   =\mathcal D^{2g-2}\sum_a d_a^{2-2g},\qquad
\mathcal D^2=\sum_a d_a^2.
```

It gives q_0=1 and q_1 equal to the number of simple objects. This is an
asymptotic topological prediction, not a prescription to impose exact
finite-size degeneracy. Fermionic targets need their spin-structure and
parity-sector interpretation; boundaries and punctures require additional
data. See [Kong and Wen, arXiv:2004.11904v2](https://arxiv.org/abs/2004.11904v2),
Eq. (15) and the following fermionic discussion.

Genus and linear size are distinct controls. Comparing geometries requires
actual surface constructions and the same intended local model family,
with any seams or defects explicit. The current reference-cell model profile
does not implement arbitrary higher-genus gluing; a genus label cannot supply
it. Preserve such predictions and missing construction capabilities without
requiring every candidate to undergo an all-genus campaign.

### Physical predictions and measurement routes

The full-chain design must ask both what numerics can calculate and what a
specified physical experiment can access. The theoretical question, the
microscopic probe, and the experiment's claim are separate. The following
routes supplement the spectral foundation; they do not prescribe one
observable ladder or promise complete classification from accessible data.

| Route | Information it can address | Required physical connection or limitation |
|---|---|---|
| Local correlations, spectroscopy, and linear response | Excitation scales, conventional order, and constraints on candidate quasiparticle descriptions | Specify probe operators, state, frequencies, and resolution. A category alone supplies neither absolute gaps nor microscopic form factors; a broad continuum is not a unique topological identifier |
| Nonlinear response, quenches, and pump-probe measurements | Conditional dynamical signatures of quasiparticle statistics | Specify preparation, pulse operators, time windows, and a controlled microscopic prediction separating ordinary dynamics from the proposed statistical effect |
| Fusion measurements | Fusion-channel probabilities, multiplicities and quantum dimensions when sufficiently resolved | Charge preparation, channel readout and coverage are part of the protocol |
| Associativity, braiding, and interferometry | Accessible gauge-invariant combinations of F/R, monodromy or twists | The physical operation and coherent phase information must be established; probabilities alone generally leave distinctions unresolved |
| Charge and thermal transport | Symmetry-dependent response and, conditionally, chiral central charge | Charge coupling/enrichment and transport conditions are additional input; a bosonic UMTC fixes c_minus only modulo 8, not an absolute thermal response |
| Entanglement and modular extraction | Total quantum dimension, sector data, or modular representation within a qualified method | Retain the existing state/region or geometry/path requirements. Numerical accessibility, experimental accessibility, and identification power are different questions |

For a concrete theoretical-to-measurement connection, prepare independent
vacuum pairs (a_bar,a) and (b,b_bar), then measure the total charge c of (a,b).
The ideal UMTC prediction is

```math
p_{ab}(c)=N_{ab}^{c}\frac{d_c}{d_a d_b}.
```

It is conditional on that preparation and readout, not a probability assigned
to an arbitrary fusion state. A lattice or experimental study must supply the
microscopic implementation of both. For these and the related routes above, see
[Bonderson, arXiv:2102.05677v2](https://arxiv.org/abs/2102.05677v2), Sections III--IV.

Pump-probe spectroscopy supplies a concrete dynamical route to investigate,
rather than a universal extractor from any correlator. See
[McGinley, Fava, and Parameswaran, arXiv:2402.06484v1](https://arxiv.org/abs/2402.06484v1)
and the model study by
[Yang, Buechele, and Trivedi, arXiv:2503.22792](https://arxiv.org/abs/2503.22792).
Select a response definition and its applicable regime before transferring
such a prediction to a different candidate.

For each selected route, connect target data and assumptions to a physical
prediction, then to a specified preparation/probe/readout, a numerical or
experimental protocol, achieved data quality, and an assessment with
alternatives. ED, DMRG, and experimental capabilities are reviewed against
that physical definition separately. Preserve real-space definitions when
translation symmetry is absent. The category must not silently supply an
anyon-creation operator or a charge detector on microscopic lattice factors.

The lattice contract defines the model. Conditional predictions belong to
the target/study connection; perturbations, regions, paths, preparations and
readout belong to the selected study; raw data and extraction belong to
their numerical or experimental source. The database links these objects and
reports which topological data are constrained and which remain unresolved.
Its [experimental requirements](../KNOWLEDGE_BASE_AND_GOVERNANCE.md#16-experimental-connections-and-future-material-extension)
keep real materials, simulator implementations, and actual experimental tasks
distinct. No universal claim that all category data are measurable, and no
new observable registry or physical-model fields, follow from this inventory.

## 7. Lattice contract and staged numerical design

The contract must let a human or AI proposer express an explicit lattice
model, and let an automated numerical consumer determine the finite problem,
applicable observations, missing information, and next affordable computation.
Study the existing ED path as a consumer and source of examples. Design the
handoff, observation requirements, and evidence feedback here; ED algorithms,
runtime implementation, and their qualification remain numerical work.

The reviewed contributor fork, most recently inspected at
`7c6329ed45817c318da4cd6b2d04760374198028`,
already has a documentation-only `lattice_contract/` with geometry and local
space vocabularies, a Hamiltonian Markdown standard, a template, examples, and
an authoring prompt for people and agents. Its standard explicitly distinguishes
normative prose from mechanical validation. These are inputs to the design,
alongside its ED capabilities and observation workflows; they are not an empty
slot to replace with an assumed JSON schema. The source and consumer scope are identified in the
[current comparison](../reports/lattice-interpreter-consumer-review-2026-09-07.md).
The existing local [lattice-model schema](../../harness/contracts/lattice-model.v1.schema.json)
and [example](../../harness/contracts/examples/toric_code.lattice-model.json)
are another representation to compare semantically, not evidence of a single
already unified proposal-to-numerics contract.

### Human and AI use of the same contract

Use structured physical definitions as the authoritative model input and an
English readable view for explanation and review. Preserve the semantics of
the existing local schema and the fork's detailed physical definitions when
designing the successor. Its content must identify every symbol, unit, domain,
reference, indexing convention, operator action, support-counting rule, and boundary
identification used by the model. Narrative explanations and predicted phases
must not silently define or modify those facts.

Specify which information is required to define the model and which is only
required for a selected numerical stage. Parameterized families can remain
parameterized until finite instantiation. Unresolved symmetry knowledge may
block a reduction or observation without making the Hamiltonian undefined.
Missing Hamiltonian-defining information must be reported rather than filled
from a model nickname or the desired answer.

References must resolve to explicit versions of shared definitions. Authoring,
consumer interpretation, and validation must agree on one scientific meaning;
an AI-generated assertion of completeness or symmetry is not independent
validation. Review examples in both directions: can an author specify the
model, and can a separate consumer recover its terms and requirements without
private context? Design checks should cover changed parameters/geometries and
missing or contradictory definitions, using existing examples and available
checks before adding runtime machinery.

Keep the physical model, optional proposal rationale/target references,
finite-instance choices, observation/campaign plan, backend configuration, and
returned evidence distinguishable. The contract connects these through the
existing assembly, instantiation, conformance, and observation semantics; it
does not put every solver setting into the physical definition. The
`lattice-model@v2` specification defines the structured fields, scalar/operator
grammar and derived rendering for the first executable profile. A Markdown
document may contain a readable view or structured blocks, but prose cannot independently
change the defining structured data. A reference to the fork's Markdown
library requires an explicit semantic conversion before automatic use.

The contract must support mechanical interpretation, faithful conversion
from a formula and its definitions, and human inspection. The
[v2 contract](lattice-model-contract-draft.md#mechanical-definition-and-formula-conversion)
owns these criteria and the expression semantics. Retain the
existing `HamiltonianProposal`, `HamiltonianAssemblySpec` and
`HamiltonianSpec` responsibilities: source mapping records completions and
changed conventions, and a generated readable view exposes the structured
meaning. Valid syntax or a plausible rendering does not establish fidelity.
The [first executable release](lattice-model-v2-release.md) supplies the
grammar, shared geometry/local-action/coupling interpreter, generated views
and bounded authoring checks. Automatic formula conversion and general
numerical adapters remain separate work. Review concrete consumers without
treating one example as the preferred scientific model.

### Derive contracts from calculation and validation needs

Start with the requested observations and their validation obligations, then
trace the information needed to produce and assess them. Use those requirements
to review the lattice contract and numerical interfaces together. Do not infer
contract completeness from a solver's argument list: a Hermitian matrix can
define an eigenproblem while leaving its physical geometry and degrees of
freedom unspecified.

The [detailed consumer requirements](lattice-contract-consumer-requirements.md)
map physical inputs, observations, quality, costs, and missing-information
behavior to the inspected fork and existing core contracts. Its gap map and
worked handoff inform the [v2 contract](lattice-model-contract-draft.md),
which defines the executable physical profile and records its comparison
with existing definitions and numerical consumers.
Existing English model examples remain physical reference cases for conversion.
The current physical scope is conventional lattices with a tensor product of
boson, fermion and qudit local spaces and a general Hamiltonian. Repeated
geometric reference cells do not imply periodic finite boundaries or
translation symmetry of H. Uniformity, range and interaction order remain
properties to assess. Nonuniform fields, disorder
and explicit distant couplings belong to the same contract. It defines a
complete factor set and H using ordinary or fermionic graded embeddings; carrier/slot
bindings are optional library authoring. Exact invariant sectors and cutoffs
remain representations of the parent model. The profile's focused checks do
not qualify a numerical solver. Stability, self-adjointness, exhaustive symmetry
classification and phase verdicts are not mandatory model fields; the physical
proposal and requested numerical study own those assessments.

For quenched disorder, the finite instance binds one fixed realized H.
The campaign owns the realization selection, correlations across scans and
averaging. Reduction and extraction methods check their needed properties
against the actual realized H, rather than its clean part or ensemble mean.

The information inventory distinguishes these responsibilities. These are
semantic distinctions, not a decision to create separate files or schemas.

| Responsibility | Information to account for | Applicability |
|---|---|---|
| Physical model definition | Degrees of freedom and local spaces, physical coordinates and canonical indexing, operator algebra and statistics, lattice supports, Hamiltonian terms, coefficients, units, boundary identifications, and physical constraints | Required to define the supported lattice problem without an expected-phase label |
| Finite problem instance | Sizes and shape, concrete parameter and boundary/twist values, and the declared physical charge or particle-number scope | Required for each calculation; family definitions may parameterize these values |
| Computational representation | Basis enumeration, dimension, state ordering, operator action, mappings to physical states, and any representation cutoff | Required for the chosen ED backend; truncation is separate from an exact finite model |
| Symmetry for computational reduction | Explicit symmetry actions, invariance for the actual Hamiltonian and finite boundary, selected sectors, coverage, and reconstruction maps | Conditional on exploiting symmetry; absent symmetry knowledge does not prevent unreduced ED |
| Observation request and method applicability | Spectral window or full spectrum, needed eigenvectors/subspaces, observable operators, and any cuts, oriented cycles, physical transformations, or parameter paths | Depends on the requested quantity; symmetry reduction and modular measurements impose different checks |
| Execution and evidence | Solver controls, precision and resource limits; resulting residuals, orthogonality, coverage, uncertainties, provenance, and outcome | Controls are inputs; achieved quality and coverage are validated outputs, never expected-answer fields |

For models with specified local degrees of freedom and tensor-product
structure, a bijection between physical coordinates and the declared linear
ordering makes a spatial region an unambiguous set of factor indices. The
lattice model need not choose a subsystem. Choosing a region for entanglement
is part of the observation request or its declared protocol, using the existing
geometry and indexing; it does not require a separate subsystem contract.
Any additional basis ordering or symmetry reduction used by the backend must
retain the reconstruction needed to apply that same physical-region selection.

For example, the public [QuSpin basis API](https://quspin.github.io/QuSpin/generated/quspin.basis.spin_basis_general.html)
separately exposes symmetry checks, projections from reduced to full bases,
and subsystem selection for entanglement calculations. These illustrate
conditional information needs; they do not select QuSpin or its API as the
framework's backend or contract.

For each requested quantity, record which information is mandatory, which is
conditional, who supplies or derives it, how it is checked, and what remains
unresolved if it is unavailable. Compare that inventory with the existing
contract before proposing additions. Physical semantics belong in the model
contract; backend encodings and solver tuning should not become physical
definitions merely because ED consumes them. Map each requirement to the
existing fork contract and numerical consumer, identify gaps, and propose the
smallest coherent profile. Trace existing examples through that proposal before
requesting implementation changes. A missing ED capability is recorded as a
consumer obligation; it does not turn this contract task into solver development.

The inventory must account for prospective modular measurements even if their
implementation follows the first spectral calculation. A coordinate-to-index
bijection fixes representation; it does not establish that a transformation
implements modular S or T. Geometry and symmetry can determine whether a
particular extraction method is applicable:

- **Symmetry overlaps:** check the microscopic action, compatibility with
  local spaces and boundary identifications, invariance of the actual finite
  Hamiltonian, and its orientation-preserving integer action on primitive
  torus cycles. Check the projected action's leakage and low-energy coverage.
  Identify the resulting modular transformation from this action and declared
  conventions, rather than assigning S or T from a rotation angle or lattice name.
- **MES overlaps:** specify the noncontractible cuts, their relative homology,
  ground-space input, and phase/particle-label ambiguities. A three-cut method
  can extract S without a lattice-symmetry assumption under its stated
  conditions; this does not guarantee a unique T. See
  [Zhang, Grover, and Vishwanath, arXiv:1412.0677v2](https://arxiv.org/abs/1412.0677v2),
  Sections II--IV, especially Section III, Eq. (12).
  `scientific-ref:Zhang_Grover_Vishwanath_MES_interferometry@arxiv_1412_0677v2`
- **Adiabatic Dehn twists:** specify a Hamiltonian deformation path, endpoint
  identification, tracked low-energy manifold, gap and transport checks, and
  control of nonuniversal and finite-size phases. This requires more than an
  index permutation or a symmetry of one Hamiltonian. A lattice-shear example
  is given by
  [You and Cheng, arXiv:1502.03192v1](https://arxiv.org/abs/1502.03192v1),
  Eq. (4), the gap discussion following Eq. (5), and Eq. (1).
  `scientific-ref:You_Cheng_lattice_shear_modular_matrices@arxiv_1502_03192v1`

The model contract supplies physical structure; the selected method declares
and checks its applicability. A declared candidate symmetry is not itself
evidence of Hamiltonian invariance or a valid modular interpretation. Preserve
raw overlaps or transport results separately from the inferred modular data.
If no supported method is applicable, retain the missing conditions and the
unresolved observation. This neither refutes the target phase nor establishes
that no alternative method could extract S/T. These requirements do not select
a universal S/T protocol or require every method in the initial consumer profile.

### Verification staged by computational cost

Cost-staged numerical verification is a confirmed design requirement. The
historical protocol at `1c208063d47de13728c84819d2e73cc52c46e673`, Sections 2--4,
already distinguished contract/physics checks, inexpensive ED screening, and
more expensive discriminating measurements. Preserve that economy while
reviewing each method's applicability and evidence rules. The old fixed budget
ratio, compulsory DMRG rung, and universal observable ladder are not required.

The following responsibilities organize a staged plan. They do not freeze a
universal order of observables or prescribe new executables:

| Stage responsibility | Work to map to existing or planned numerical capabilities | Contract information and returned decision |
|---|---|---|
| Definition, applicability, and cost checks | Resolve definitions, finite geometry, terms, constraints, nominated symmetries, and representation size before expensive runs | Report model validity, method prerequisites, estimated resources, and items to repair or supply; a definition error is not a phase refutation |
| Small-instance screening | Use affordable ED spectra to identify candidate manifolds, splitting and isolation gaps; assess covered sectors and relevant local diagnostics | Record sizes, geometry, achieved coverage, uncertainty, screening policy, and reasons to continue, revise, or defer; a finite-cluster gap or screen pass is not full identification |
| Targeted follow-up | Select computations addressing the remaining alternatives, such as additional sizes/sectors, loop operators, responses, or applicable entanglement/modular measurements | State the unresolved scientific question, added cost, dependencies, discriminating observations, and what the result can establish |
| Confirmatory study within the available ED budget | Assemble the selected finite-size, geometry, parameter, or perturbation study and the justified analysis family | Retain scoped support, counterevidence, or unresolved claims and their limits; expensive or unavailable observations remain explicit |

Actual scheduling follows dependencies and estimated/measured computational
cost, including Hilbert-space/sector dimensions, requested spectrum and states,
parameter/path sampling, precision, memory, and extraction cost. A modular
overlap may be economical for one model while a larger spectral calculation
dominates another; do not assign a universal cost rank from the observable's
name. Reuse compatible completed validated results with their provenance.

Each stage plan states its input requirements, allowed methods, computation
budget, requested observations, achieved-quality checks, and rules for
continuation, revision, stopping, or deferral. These belong to numerical
requests/campaigns linked to the model contract. Increasing size or changing
the next request must not silently change the Hamiltonian family. This makes
later method requirements visible without making every later observation a
prerequisite for the first small calculation.

Only appropriately calibrated screens may gate expensive follow-up; advisory
proxies can rank candidates but cannot establish physical rejection. Record
false-negative concerns, exploration/validation selection, screened-out
attempts, and the full denominator. Resource-based deferral, method
inapplicability, and numerical failure remain distinct from scientific
counterevidence. Promotion reflects the stated scientific question and policy,
not a demand to reproduce the target answer.

Keep unexpected candidate phases available for alternative-target assessment.
A target-specific early screen may prioritize its intended target, but its
screening yield cannot be reported as total TQFT discovery yield. The retention
and follow-up policy must make this selection visible without requiring every
screened candidate to receive every costly observation.

ED is a numerical method with its own implementation and accuracy obligations.
It can supply scoped physical evidence; it is not restricted to screening for
a later solver. DMRG is not a condition for retaining or assessing an ED result.
A conclusion requiring larger systems remains unresolved until suitable
evidence is obtained.

The following are review questions, not a frozen protocol or test list:

| Design question | Evidence needed before accepting a concrete method |
|---|---|
| Does the Hamiltonian implementation match the model? | Independent checks of geometry, local spaces, operators, coefficients, constraints, and finite-instance action; small periodic geometries must preserve any distinct parallel edges |
| Which part of the spectrum is established? | Appropriate residual, orthogonality, degeneracy, and coverage checks; small full-spectrum references are a candidate control, while a few accurate eigenvectors alone do not establish complete low-energy coverage |
| Which observables answer the selected question? | Applicability and discriminating power of proposed spectra, responses, loop operators, entanglement, or modular measurements, tested on controls |
| What limits numerical inference? | Precision, spectral selection, geometry, finite-size corrections, and any representation approximation, separated and assessed |
| How are false positives detected? | Suitable negative or distorted controls and competitive explanations, alongside positive controls |
| What supplies independent assurance? | Checks targeting different plausible error sources; repeated sessions or two frontends sharing a kernel do not automatically supply independence |

Toric code supplies a minimal contract walkthrough. Other existing examples
and deliberate omissions should expose differences in physical semantics,
stage readiness, and AI interpretation. Contract review traces information
through the existing numerical path and records implementation gaps for its
maintainers. It does not require this integration line to build or qualify the
ED runtime. Numerical qualification, automated proposal performance, and
target-discrimination trials retain their own scopes and owners.

### Method-specific issues already identified

Before adopting a MES or momentum-polarization implementation, resolve these
issues in its own domain:

- Vacuum identification cannot in general use overlap magnitudes alone.
  For toric code every modular S-matrix entry has magnitude `1/2`.
  Two arbitrarily ordered MES bases do not justify a unique labelled modular
  matrix. Review the additional information and ambiguity handling in
  [Zhang, Grover, and Vishwanath, arXiv:1412.0677v2](https://arxiv.org/abs/1412.0677v2),
  Sections II--V, especially the toric-code example.
  `scientific-ref:Zhang_Grover_Vishwanath_MES_interferometry@arxiv_1412_0677v2`
- Momentum polarization must specify translation distance, circumference,
  sector identification, phase conventions, and remaining corrections.
  For a one-site partial translation, the leading exponent in
  [Tu, Zhang, and Qi, arXiv:1212.6951v1](https://arxiv.org/abs/1212.6951v1),
  Eqs. (1) and (11), contains `2*pi*i*(h_a-c/24)/L_y`.
  A sector-ratio phase therefore cannot be read directly as `2*pi*h_a`
  without specifying the reference sector, normalization, and correction
  control.
  `scientific-ref:Tu_Zhang_Qi_momentum_polarization@arxiv_1212_6951v1`
- MPS transfer-matrix diagnostics cannot be assumed available for an arbitrary
  ED calculation. Finite-size error envelopes and any convergence-form
  requirements need their own justification; monotonic convergence is not a
  universal condition.

These observations retire unsafe shortcuts. They do not select MES, momentum
polarization, or a replacement extractor as mandatory for the first ED study.

## 8. Mechanisms, construction routes, and feedback

### Construction capabilities and complementary outputs

General lattice Hamiltonians are the physical development mainline. The route
inventory retains specific scientific uses recovered by the
[early-design audit](../reports/early-realization-design-preservation-audit-2026-09-04.md).
It is a design map, not a claim that these constructors or numerical profiles
are implemented. A selected backend must declare its required input structures,
supported domain, actual output, exact guarantees, outstanding numerical
obligations, and reasons it cannot proceed, using the existing construction
and backend contracts.

| Route | Scientific use and output | Input and evidence boundary |
|---|---|---|
| General interacting lattice models | Primary candidate families, direct proposals, mutations, hybrid constructions, and simpler interactions/local spaces | Explicit local degrees of freedom, operator algebra, geometry, couplings, and constraints; each finite study enters the shared numerical path |
| Levin-Wen/string-net and quantum-double constructions | Controlled constructors, exact reference claims, calibration models, and anchors for deformation | Check the required fusion or group/cocycle input and the particular construction; identify its center/double output and its relation to the intended target |
| Quadratic and free-Majorana constructions | Solvable reference models and proposal anchors within a declared class | Check the mapping, boundary conditions, gauge constraints, and physical-sector projection where applicable; a solvable auxiliary Hamiltonian is not automatically the physical model |
| Walker-Wang constructions | A bulk construction result and a separate possible boundary-realization study | Check the unitary braided input and dimensional claim; retain bulk-only output when the boundary remains unresolved, without inferring a standalone lower-dimensional realization |
| Coupled-wire constructions | A bounded construction grammar, controlled starting points, wire predictions, and studies toward more isotropic regimes | Define wire degrees of freedom and couplings; distinguish algebraic checks, relevance/IR assumptions, and evidence for continuation beyond the controlled window |
| Continuum many-body models, including FQHE | Independent realization studies, parent-model controls, and possible chiral calibration cases | Specify the physical Hamiltonian, geometry, flux, filling, statistics, pseudopotentials where used, and projection/cutoff; a parent-state or zero-mode result does not establish a thermodynamic gap |
| Model-wavefunction/conformal-block proposals and continuum-to-FCI studies | Candidate states or Hamiltonians, lattice realizations, and comparisons between constructions | State whether an explicit Hamiltonian and checked parent relation exist; justify projection/discretization and the physical comparison rather than transferring phase evidence from ancestry |
| Parton, gauge-theory, strong-coupling, and perturbative-gadget approaches | Physical candidates and conditional derivations that can accompany them | Expose projection, fluctuations, approximations, error/control windows, and unverified steps; failure of one derivation does not by itself exclude the candidate phase |
| Topological actions, Chern-Simons/BF, and K-matrix presentations | Independently useful typed TQFT presentations and conditional mechanism outputs | Check the presentation-to-target relation within its domain, including conventions and additional structures; writing an IR action supplies no microscopic realization evidence |

Toric code and the untwisted Z3 quantum double serve as calibration cases for
the complete category-to-model-to-evidence chain. Their purpose is to expose
conversion, convention, numerical and feedback errors against controlled
references; actual coverage must name the stages exercised. They are not the
primary model-proposal outputs. The mainline seeks microscopic realization
candidates and evidence for their low-energy theories, including candidates
outside known exact construction families. Expanding a reference family or
passing its regression tests does not establish model novelty or general
proposal capability. Controlled constructions remain optional proposal anchors;
an unavailable construction witness is not a rejection rule for other routes.

The controlled string-net example is grounded in
[Levin and Wen, Section IV.2](https://arxiv.org/abs/cond-mat/0404617v2);
the center-valued excitation description is stated in
[Christian et al., abstract](https://arxiv.org/abs/2303.04711v1).
`scientific-ref:Levin_Wen_string_net_construction@arxiv_cond_mat_0404617v2`
`scientific-ref:Christian_et_al_string_net_center@arxiv_2303_04711v1`
For the dimensional and input scope of the Walker-Wang construction, see
[Walker and Wang, abstract](https://arxiv.org/abs/1104.2632v2).
`scientific-ref:Walker_Wang_bulk_construction_scope@arxiv_1104_2632v2`
The wire-construction and lattice/FCI starting-point roles are illustrated by
[Teo and Kane, abstract](https://arxiv.org/abs/1111.2617v1).
`scientific-ref:Teo_Kane_coupled_wire_construction@arxiv_1111_2617v1`
These sources motivate capabilities, not universal route coverage or
qualification of a repository implementation.

Center, Witt, and Lagrangian-algebra information can guide route selection
when its supporting structures and premises have been checked. Dimension,
fusion, or modular-data filters are not an algebra witness. The relevant
mathematical boundary is recorded in
[DMNO, Definition 4.6 and Corollary 4.1](https://arxiv.org/abs/1009.2117v2).
`scientific-ref:DMNO_Lagrangian_algebra_center@arxiv_1009_2117v2`
Likewise, a categorical operation such as stacking, gauging, or condensation
needs a checked physical construction before it establishes a relation between
Hamiltonians. A construction's refusal or an unavailable witness does not
establish that no other physical route exists. The audit records the scoped
obstructions and unsafe historical shortcuts that must not be restored.

A complementary branch can produce a proposal, a checked construction
subclaim, or a scoped model result before a corresponding lattice candidate
exists. Translation between a wire/continuum model and a lattice model requires
an explicit map and assessment of its assumptions. A continuum Hamiltonian
whose IR is being investigated differs from an action already presenting the
intended IR. An orbital index can define a numerical basis without defining a
spatial site: orbital and spatial entanglement requests need their own physical
interpretations. This does not add a subsystem contract for a lattice model
whose local factors and spatial indexing are already defined.

Reuse target interpretation, claim scoping, evidence retention, and applicable
comparison semantics. A concrete branch may reuse ED kernels while requiring
different physical inputs and extractors. Add such support when a selected
study demonstrates the need; do not impose a universal site-based schema or
build an independent evidence framework for each route.

### Mechanisms and their four connections

An effective theory or mechanism is an optional companion, with several
companions allowed for one model. Retain each construction, parameter window,
observable class, assumptions, and whether it preceded the measurements.

| Connection | Information passed | Scientific use |
|---|---|---|
| Anchor | A controlled limit or reference model, with its own checks | Start a proposal or deformation study; verify the anchor and test continuation |
| Prediction and falsifier | Expected observables, applicability scales, uncertainties, and possible failure signatures | Use explicit predictions as research hypotheses and compare with frozen observations; numerical method selection and quality remain independently owned |
| Comparison and diagnosis | Measured observations and their numerical quality returned to each mechanism | Test predictions, locate failing assumptions or steps, and build validity maps by parameter window and observable class |
| Presentation and correspondence | A typed relation to a target or effective description, with dependencies | Retain exact, conditional, or conjectural explanation without replacing the microscopic realization assessment |

Separate exact checked subclaims, controlled approximations with stated error
and parameter domains, and conjectural steps. A checked subclaim retains its
grade; it does not prove an unverified microscopic-to-IR step. A combined
argument exposes shared dependencies and avoids counting predictions or reused
data as independent measurements.

Failure of a perturbative assumption can invalidate that argument while the
model and another companion remain viable. Before attributing a disagreement,
check transcription, implementation, observation applicability, and numerical
quality. A trustworthy mismatch may then refute a scoped prediction. Mechanism
validity, realization evidence, and operational states remain distinct.
Post-hoc explanations can be useful, with their origin and further tests visible.

### Search strategy as a research question

Proposal methods can be deterministic, LLM-assisted, literature-informed, or
human. Their origin has no acceptance authority. Family instantiation,
mutation, hybridization, new-family proposals, anchor-and-deform search, and
few-body simplification are configurable proposal strategies. Cost-staged ED
verification is required independently of which proposal strategy is chosen.
The current proposal direction is LLM-intensive research, with scientific
capability prioritized over token economy. The
[proposer design draft](lattice-proposer.md) connects that direction to the
existing category input, physical model, evidence and DSH host. It preserves
method-independent checks; research tools and numerical budgets have separate
roles, and the old category-pilot allocation is not a lattice-search policy.
Family playbooks should summarize retained evidence, failed attempts, and
applicability, rather than becoming uncheckable success stories.

Compare mechanism-guided and direct proposal empirically under declared
budgets, control arms, and adequate exploration. Calibrated inexpensive ED
screens precede selected more costly follow-up under the staged plan; the
concrete method order depends on cost and applicability. Cost or tractability
ranking is separate from physical rejection. A learned proxy is an acquisition
tool, not a verifier, and its data and selection history remain visible.

Evaluate scoped evidence yield, informative exclusions, unresolved cases,
coverage, computational cost, and human intervention. Keep novelty, model
equivalence, heuristic deduplication, and category identity distinct. Retain
attempted and screened-out candidates and the denominator used in comparisons.
Hold out suitable validation from proposal/analysis tuning; freezing a tuned
configuration does not make its training observations independent evidence.
No fixed proposal ratio or mandatory phase identification for every miss is
inherited from the historical plan.

Bounded searches for solvable models and opportunistic exact-structure
recognizers can yield independent scientific results and new controls. State
the recognized class and check its witness; a failed recognizer does not prove
general unsolvability. Few-body, small-local-space, and platform-constrained
realizations are separate optimization objectives. Experimental predictions
and evidence are confirmed database outputs, while the historical cold-atom
flagship remains an explicit prioritization question. No particular platform
defines success for all candidates. Use the distinct experimental paths in
Knowledge governance, Section 16; material DFT/strong-correlation integration
is outside this version's design scope.

### Retained knowledge and qualification across routes

Retain model, target, construction, mechanism, observation, and assessment as
related scientific subjects. A scoped coverage view over named target and
route sets can distinguish checked construction, numerical support,
counterevidence, obstruction within a declared domain, and unresolved work.
It is a derived view of claims, not a universal realization census or a single
score. Preserve both supporting and contrary evidence and untested regions.

Dependency changes can require invalidation or reanalysis of affected claims.
A changed acceptance policy can change coverage without changing the raw
observations. Preserve old inputs, assessments, policies, and selection history
alongside successors, following existing knowledge governance. Useful retained
ED studies do not require activation of a public database writer.

Qualification follows the capability and scientific error being tested. In
addition to positive controls, select relevant tests of trivial or
symmetry-breaking alternatives, near-critical finite-size ambiguity, accidental
degeneracy, incomplete sector coverage, incorrect model assembly, and
normalization or label/orientation ambiguity. Shared modular fingerprints,
dependent observables, and adaptive false positives matter when qualifying
target identification or search. Independent constructions and suitable chiral
or fermionic examples broaden the corresponding domains when those methods
are selected. Toric code alone cannot supply this coverage, and every control
need not be implemented in the first increment.

Qualification of a method and routine use of that qualified method are separate
tasks. Independent checks should target plausible shared errors; two frontends
with the same kernel do not establish independence. Numerical feedback improves
subsequent proposals and measurement choices without rewriting past evidence
or relaxing confirmation criteria to obtain the intended result.
