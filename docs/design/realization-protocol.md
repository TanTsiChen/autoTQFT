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

The diagram describes the mainline lattice study's scientific responsibilities,
not settled package boundaries or a requirement for one executable per box.
Complementary outputs in Section 8 retain their own claim scopes.

```mermaid
flowchart LR
    C["Verified category and typed target"] --> P["Model proposal"]
    P --> H["Explicit Hamiltonian"]
    H --> N["Implementation checks and numerical solution"]
    N --> O["Observations and quality evidence"]
    O --> A["Scoped evidence assessment"]
    C --> A
    A --> P
    E["Optional mechanism or effective theory"] -.-> P
    H -.-> E
    O -.-> E
```

Preserve the existing distinction between model specification, compiled
implementation, raw numerical results, observable estimates, analysis, and
physical interpretation. The names in
[Theory and realization contracts](../THEORY_AND_REALIZATION_CONTRACTS.md)
are an existing vocabulary to review and reuse, not evidence that all of
their draft formats already have qualified implementations.

The numerical component must also accept a fully specified lattice problem
without a target category and retain meaningful observations. Target
comparison is a downstream use of those observations. Target knowledge
needed to construct a Hamiltonian or choose an observable is explicit input;
it must not silently become an observed result.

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

General lattice Hamiltonians are the development mainline. Complementary
routes remain scientifically useful in their own right and may also propose
or explain lattice candidates:

| Route or output | Design responsibility |
|---|---|
| General lattice Hamiltonian | Drives the initial model contract, finite-instance compilation, automated ED, and numerical evidence path |
| Coupled-wire model or construction | Retain wire degrees of freedom, couplings, controlled limits, and assumptions behind the proposed IR; a useful result need not first be converted into a two-dimensional lattice model |
| Continuum many-body model, including FQHE candidates | Retain the physical Hamiltonian, geometry, Hilbert space, and any projection or cutoff; assess numerical evidence for that declared model and representation |
| Topological action or K-matrix presentation | Retain the checked relation to the typed TQFT and any derivation assumptions; a presentation alone supplies no microscopic realization evidence |

A branch can produce a proposal, a checked construction subclaim, or a scoped
model result before a corresponding lattice candidate exists. Translation
between a wire/continuum model and a lattice model requires an explicit map
and assessment of its assumptions; a finite basis index alone does not supply
that physical correspondence. Do not equate a continuum many-body Hamiltonian
with an action that already describes its proposed topological IR.

Reuse target interpretation, claim scoping, evidence retention, and comparison
semantics where appropriate. Keep model-specific physical inputs and method
applicability explicit rather than requiring every branch to use a site-based
lattice representation. Add executable support when a concrete branch study
justifies it; this scope does not prescribe a universal model schema or a
second execution framework.

An effective theory or mechanism is an optional companion. It may suggest a
Hamiltonian, controlled limit, observable, or falsifier, and later explain
observations. Its existence is not a prerequisite for proposing or studying a
model.

Separate exact checked subclaims, controlled approximations with stated error
and parameter domains, and conjectural steps. A checked subclaim retains its
own evidence grade and assumptions. It does not prove an unverified step from
a microscopic Hamiltonian to its IR. A combined argument must expose those
dependencies and avoid counting the same information twice.

Failure of a perturbative assumption can invalidate that argument without
excluding the model's target phase. Numerical-quality acceptance does not use
agreement with the mechanism. Conversely, a trustworthy mismatch can refute
the mechanism's prediction within its domain. Model outcomes, mechanism
outcomes, and operational states are separate.

Known constructions, direct proposal, perturbation of an anchor, and searches
for generic models are candidate methods. Experimental-platform restrictions,
construction families, proposal quotas, and resource allocation are explicit
study choices to evaluate during development. They do not define scientific
success for every realization task.

Evaluate search with scoped realization evidence, informative exclusions,
remaining ambiguity, cost, and human intervention. Distinguish reproduction,
a new microscopic realization, a new parameter region, and a new topological
phase. Track both attempted and screened-out candidates. Numerical feedback
can improve proposals and method selection without changing prior evidence or
quietly relaxing confirmation criteria.
