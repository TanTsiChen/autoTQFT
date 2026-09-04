# Realization research and automated lattice ED design

**Audience:** theory, lattice-model, and numerical-method contributors
**Status:** confirmed scientific requirements; concrete designs remain provisional
**Purpose:** guide incremental development of the realization research loop
**Decision:** [ADR 0055](../decisions/0055-category-to-lattice-research-and-incremental-ed-design.md)

The [scientific overview](../SCIENCE_OVERVIEW.md) owns the research objective.
This page owns realization design requirements and unresolved design choices.
The [roadmap](../ROADMAP.md) owns execution order, [status](../../STATUS.md)
owns implemented capabilities, and [architecture](../ARCHITECTURE.md) owns
live code. This document does not qualify an extractor, freeze a schema,
establish a numerical result, or activate a scientific writer.

## 1. Confirmed requirements and provisional choices

The confirmed direction is an automated loop from category proposal and exact
verification to target-conditioned lattice proposal, numerical
characterization, scoped evidence assessment, and subsequent research.
Realization work can consume one suitable verified target while category
development continues. The initial numerical scope is ED; DMRG follows later.

The engineering deliverable of this integration line is a reusable automated
ED framework for the numerical part of that research loop. Toric code serves
as a minimal test example for the framework. Reproducing its known answer is
a calibration check, not the development objective or the framework's
completion criterion.

General lattice models drive current framework development. The broader
[scientific scope](../SCIENCE_OVERVIEW.md#from-category-to-realization) also
retains coupled-wire constructions, continuum many-body models such as FQHE
candidates, and topological action presentations as complementary outputs.
Section 8 distinguishes their roles; preserving them does not require the
first ED implementation to support every route.

Keep three choices separate. The scientific mainline connects verified targets
to physical candidates and tested realization claims. Construction routes
provide alternative ways to propose or derive those candidates. Numerical
methods provide capabilities for testing them. ED is the first numerical
method; it is neither a class of physical realizations nor the complete
scientific objective. Evidence retention, method qualification, and search
accounting serve all routes.

| Confirmed requirement | Choice to confirm during development |
|---|---|
| Exact target data and explicit TQFT interpretation | First target, supported input profile, and concrete interchange format |
| Explicit model and independently checked implementation | Hamiltonian representation, compiler boundary, geometry, and basis |
| Reusable automation for a declared class of lattice inputs | Initial supported capabilities, execution entry, and extension boundaries |
| Reliable finite-system solutions and observations | ED algorithm, spectral coverage, observable set, and extraction methods |
| Evidence independent of the desired answer | Information boundaries, error models, controls, and acceptance criteria |
| Preserved hypotheses, alternatives, failures, and feedback | Concrete record shapes, search policy, and presentation |
| Independent theory and realization development | Smallest adapter and package boundaries demonstrated by the first case |
| Complementary model and presentation routes remain in scope | First bounded branch study and its model-specific inputs and checks |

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
  scientific conclusions those observations could support; and
- the search and analysis history that selected this study.

A braided-category receipt alone does not establish every structure needed
by a physical target. Check the actual target's prerequisites. Global
category classification, external-database exhaustion, and public database
release are separate propositions, not prerequisites for one bounded study.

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

```mermaid
flowchart TD
    C["Category and symmetry proposal"] --> V["Exact completion, verification, identity"]
    V --> T["Typed target and prediction data"]
    T --> P["Construction and model proposal"]
    P --> H["Explicit model and finite instances"]
    H --> N["Conformance, numerical solution, extraction"]
    N --> O["Observations and achieved quality"]
    T --> A["Analysis and realization assessment"]
    O --> A
    T --> B["Complementary model and presentation studies"]
    B -. explicit bridge .-> H
    B --> K["Retained claims, artifacts, and selection history"]
    V --> K
    A --> K
    K -. research questions .-> C
    K -. next candidates and tests .-> P
    E["Mechanisms and controlled limits"] -.-> P
    E -. predictions for study planning .-> N
    O -. validity tests .-> E
    E --> K
```

These are logical responsibilities, not settled packages or one executable per
box. All stages retain the artifacts needed to check their claims; the diagram
shows selected connections rather than every storage operation. The mechanism
arrow supplies planning information, never replacement observations. Section 8
specifies its four connections and the complementary routes.

### Handoffs and existing semantic owners

| Responsibility | Consumes and produces | Check at the boundary |
|---|---|---|
| Exact theory | Proposals become complete category artifacts, verified structures, and scoped identity evidence | Reuse the qualified exact verifier and public artifact reader; a proposal or partial table is not a verified target |
| Target interpretation | Verified artifacts plus the physical question become a `RealizationTargetSpec`, requested topological data, conventions, and hypotheses | Check actual prerequisites, request accounting, and missing data; no implicit category-to-TQFT cast |
| Construction and proposal | Target, constraints, optional seeds/mechanisms, and search history become a candidate model or construction result | Declare applicability, actual output-to-target relation, assumptions, guarantees, and remaining obligations |
| Model and finite instance | `HamiltonianAssemblySpec` and `HamiltonianSpec` plus parameters, size, geometry, boundaries, and sectors become a `HamiltonianInstantiationSpec` | Establish an explicit physical problem independently of solver encoding and expected phase |
| Compilation and conformance | The finite problem becomes a basis/operator implementation and a checked `CompiledHamiltonian` | Conformance checks address agreement with the model; solver residuals alone do not check this |
| Campaign and numerical execution | Requested observations, applicability, resources, and run choices become `RawNumericalRun` artifacts and achieved-quality assessments | Record coverage, convergence, failures, and actual execution; planning estimates are not measured quality |
| Extraction and comparison | Raw data become `ObservableEstimate` records; prediction data enter downstream through `ObservableComparisonSpec` | Keep definition, normalization, uncertainty, gauge/label freedoms, competitors, and applicability explicit |
| Analysis and assessment | Estimates and dependent data enter an `AnalysisFamily` and `EvidenceAssessment` | Preserve alternative analyses, shared-data dependence, missing evidence, and scope of each conclusion |
| Research history and feedback | Artifacts and claims become retained relations, coverage views, and next questions | Preserve dependencies and selection denominators; reruns or new policies produce scoped successors |

The semantic owners are
[Theory and realization contracts, Sections 6--10](../THEORY_AND_REALIZATION_CONTRACTS.md),
[Claims and evidence, Sections 9--13](../SCIENTIFIC_CLAIMS_AND_EVIDENCE.md), and
[Knowledge governance, Sections 10 and 13--15](../KNOWLEDGE_BASE_AND_GOVERNANCE.md).
These names do not imply that every draft format already has a qualified
schema or writer. Several responsibilities may live in one small module. Reuse
them before creating a new lattice contract, registry, or authority envelope.

### Independent entries and many-to-many relations

A study can start from a supplied verified target, a fully specified model,
or a complementary construction. Numerical execution accepts a specified
lattice problem without a target category and retains useful observations.
Comparison can be added later, with its post-hoc origin recorded. Numerical
data may also motivate new category candidates; those candidates still enter
the exact theory loop and remain only compatible interpretations until the
identification claim has adequate evidence.

One target can have several models and construction routes. One model family
can have different phase hypotheses in different parameter regions. Several
mechanisms and analyses can coexist. Correspondences therefore bind a target,
model, parameter and geometry scope, evidence, and unresolved alternatives;
they are not a permanent category label on a model family.

Construction seeds and lineage can cross the theory boundary as immutable
inputs when useful. Algebraic or affine symmetry used in category generation,
categorical symmetry, microscopic Hamiltonian symmetry, and an action used in
a numerical representation are distinct objects. Record any map between them;
do not inherit a physical symmetry from a shared name.

## 4. Development boundary with theory

Develop the integration line on `integration/category-lattice-ed` in its own
worktree. Consume completed immutable theory results through a reviewed public
reading and validation boundary. Bind the actual category bytes, required
profile claims, conventions, identity evidence, and producing revision.
Choose a compatible reader explicitly; a content hash binds bytes but does
not establish their mathematical meaning.

Keep target interpretation and lattice-facing transformations on the consumer
side. Do not depend on private theory helpers, a mutable internal object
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

## 5. Independence from desired outcomes

Target conditioning is appropriate for proposal, experimental design, and
comparison. Acceptance must instead follow declared evidence requirements.
Blind extraction where feasible, and record any target information actually
used. Blinding alone does not prove independence: a familiar Hamiltonian can
reveal its expected phase.

Before confirmatory use, fix the hypothesis set, analysis choices, quality
conditions, comparison rules, and stopping criteria. Preserve amendments and
exploratory analyses. Data used to tune a proposal or analysis do not become
independent confirmation merely because the final configuration is frozen.
Use the existing [selection-provenance requirements](../THEORY_AND_REALIZATION_CONTRACTS.md#10-search-selection-provenance).

A mechanism's predicted scale may guide sizes or diagnostics. It must not
silently fix the measured gap, force a favorable scaling ansatz, or justify
discarding a disagreement. Record which choices used that prediction and test
the adequacy of the resulting measurements and analyses on their own terms.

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
applicability. Neither a universal theory-free observable battery nor an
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

Modular data remain useful but do not uniquely determine every category.
Preserve unresolved distinctions when the chosen observations cannot separate
them; an exactly verified reconstruction is still only one compatible
candidate unless the identification claim has additional evidence.
See [Mignard and Schauenburg, arXiv:1708.02796v2](https://arxiv.org/abs/1708.02796v2),
Lemma 3.1 and Corollary 4.2.
`scientific-ref:Mignard_Schauenburg_modular_data_incomplete@arxiv_1708_02796v2`

## 7. Automated ED framework and incremental design

Given a lattice-model specification and numerical request within its declared
capabilities, the framework should automate input and implementation checks,
method and resource planning, ED execution, applicable observable extraction,
numerical-quality assessment, and result retention. A realization study adds
comparison with an independently verified target through the boundary in
Section 4. Standalone numerical execution does not require a target category.

Generality is defined by supported inputs and capabilities, not by a promise
to solve every lattice model. Model-specific geometry and operator definitions
enter through explicit scientific inputs or checked implementations. The
shared execution and evidence logic must not dispatch on a test model's name
to supply its expected degeneracy, observables, or conclusion. A known-answer
oracle belongs to the test comparison, separate from numerical production.

The first implementation must demonstrate a reusable automated path: the
minimal example and controls use the same entry, produce observations through
the same checked stages, and retain adequate, inconclusive, and failed outcomes
without manual reconstruction of intermediate evidence. Changing a model or
parameter within the supported input profile must not require rewriting the
shared workflow or acceptance logic. Passing a hand-assembled toric-code
calculation alone does not establish this property.

These are framework requirements, not fixed package boundaries, a schema,
or a mandatory universal observable battery. Concrete interfaces and the first
supported profile remain subject to incremental confirmation.

### Derive contracts from calculation and validation needs

Start with the requested observations and their validation obligations, then
trace the information needed to produce and assess them. Use those requirements
to review the lattice contract and numerical interfaces together. Do not infer
contract completeness from a solver's argument list: a Hermitian matrix can
define an eigenproblem while leaving its physical geometry and degrees of
freedom unspecified.

The initial information inventory should distinguish these responsibilities.
These are semantic distinctions, not a decision to create separate files or
schemas.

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
definitions merely because ED consumes them. Confirm the smallest supported
profile, exercise it through the minimal example and controls, and refine the
contract when the implementation exposes a concrete missing requirement.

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
a universal S/T protocol or require all routes in the first implementation.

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

Toric code supplies the minimal test example; controls must also exercise
different numerical outcomes and missing or invalid evidence through the same
framework. The finite geometries, observables, criteria, and control set remain
to be confirmed. These cases can qualify particular capabilities within their
tested domains, not establish generality from one known answer. Proposal,
feedback, and target-discrimination performance need their own trials and
accounting. A realization study may end in support, counterevidence, or an
informative inconclusive result.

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
| Prediction and falsifier | Expected observables, applicability scales, uncertainties, and possible failure signatures | Choose informative sizes, parameters, measurements, and resource estimates; keep predictions separate from observations |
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
few-body simplification are candidate strategies, not a compulsory funnel.
Family playbooks should summarize retained evidence, failed attempts, and
applicability, rather than becoming uncheckable success stories.

Compare mechanism-guided and direct proposal empirically under declared
budgets, control arms, and adequate exploration. Calibrated inexpensive ED
screens and later methods can guide resource allocation. Cost or tractability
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
realizations are separate optimization objectives. The historical cold-atom
flagship remains an explicit prioritization question; general lattice priority
neither makes it mandatory nor removes future platform-native measurements and
experimental connections.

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
