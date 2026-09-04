# Category-to-lattice research and ED evidence design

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

| Confirmed requirement | Choice to confirm during development |
|---|---|
| Exact target data and explicit TQFT interpretation | First target, supported input profile, and concrete interchange format |
| Explicit model and independently checked implementation | Hamiltonian representation, compiler boundary, geometry, and basis |
| Reliable finite-system solutions and observations | ED algorithm, spectral coverage, observable set, and extraction methods |
| Evidence independent of the desired answer | Information boundaries, error models, controls, and acceptance criteria |
| Preserved hypotheses, alternatives, failures, and feedback | Concrete record shapes, search policy, and presentation |
| Independent theory and realization development | Smallest adapter and package boundaries demonstrated by the first case |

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

The diagram describes scientific responsibilities, not settled package
boundaries or a requirement for one executable per box.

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

## 7. ED design questions to resolve on concrete cases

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

Known controlled models, with toric-code ED as an initial candidate, can qualify
the first implementation. The exact target, finite geometries, observables,
criteria, and control set remain to be confirmed. A known-answer reproduction
measures instrument capability; proposal and feedback performance need their
own trials and accounting. The first useful closed loop may end in support,
counterevidence, or an informative inconclusive result.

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
