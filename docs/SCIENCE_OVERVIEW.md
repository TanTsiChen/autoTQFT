# Scientific overview

autoTQFT aims to automate propose-and-verify research for topological phases.
Category proposal/search and exact verification supply mathematical inputs for
model proposal; separately qualified physical interpretations supply target
predictions. General lattice models are the development mainline.
Verifiable finite-size numerical characterization then assesses whether a
candidate supports the intended TQFT or another legitimate TQFT at low energy,
excludes a stated realization claim, or leaves the interpretation unresolved.
Evidence feeds subsequent proposals and tests.

The eventual knowledge base must connect this chain to physical experiments:
export conditional predictions and feasible measurement routes, and retain
experimental support, counterevidence, and unresolved interpretations. Real
materials and quantum simulators require different model-to-system evidence;
their results cannot be merged into an undifferentiated realization claim.

The central physical question is: given a verified category and the structures
that specify its intended TQFT, which microscopic models can realize that
theory at low energies, under which physical constraints, and what evidence
supports or excludes each proposed realization? Automation must preserve the
possibility that a construction is unavailable, a candidate fails, or the
accessible data cannot distinguish the remaining hypotheses.

This supports several distinct scientific outputs:

- complete verified categories, typed TQFT presentations, and scoped identity
  or classification results;
- mathematical constructions, reductions, counterexamples and reusable method
  implementations, with their assumptions and evidence strength explicit;
- physical candidates and checked construction claims, including new or
  simpler realizations and independent constructions of a previously studied
  target;
- reproducible observations and scoped realization assessments, including
  affirmative evidence, counterevidence, and unresolved alternatives;
- parameter-region and mechanism-validity knowledge, with assumptions and
  untested regions visible;
- experiment-facing predictions, measurement requirements, and scoped links
  between theoretical data, numerical studies, and actual measurements; and
- measured search performance and realization coverage for declared target
  and route sets, retaining unsuccessful attempts and informative exclusions.

A new model for a known phase, a new category, a solvable model, and improved
evidence for a known candidate are different achievements. The knowledge base
preserves their relations and histories; none is inferred from a generic
success flag. Global classification and universal decidability of physical
realization are not prerequisites or promises of this research loop.

The current end-to-end design can use known verified categories, including a
small development collection derived from explicit external inputs. Complete
supplied category data, or outputs of applicable known constructions, cross
the required exact verification boundary. Source-data self-consistency alone
does not establish a category. Discovering an unknown category, completing a
high-rank search, or closing an external database is not required to exercise
category input, lattice proposal, numerical assessment, and feedback.

Preserve external origin, useful construction lineage, available structural
data, and graded realization seeds for downstream model proposal. This target
collection is separate from source-blind production benchmarks and is not a
claim of internally discovered categories or a public database release.
Identity deduplication must not erase scientifically distinct sources of
guidance. The [scientific audit](reports/realization-scientific-correctness-and-target-bootstrap-audit-2026-09-04.md)
records the mathematical, source-data, and implementation boundaries.

This page explains the scientific hierarchy. [Status](../STATUS.md) owns
current results and the [roadmap](ROADMAP.md) owns execution order.

The [first matrix research release](ROADMAP.md#first-matrix-research-release)
is a finite step toward this objective: executable structured/generated
high-rank and multiplicity-bearing category research, not merely reproduction
of low-rank scalar records. Objects, useful methods and checked relations are
scientific outputs; unrestricted classification, universal physical realization
and guaranteed novelty are not engineering completion conditions. Existing
bounded external and enumeration obligations keep their agreed scopes.

## The objects are not interchangeable

A based ring records fusion multiplicities

\[
X_a X_b = \sum_c N_{ab}^{c} X_c.
\]

It is necessary categorical data, but it is not a fusion category. A fusion
category additionally needs associators `F` satisfying all pentagon and unit
constraints. A braided fusion category needs complete braiding data `R`
satisfying both hexagons. Pivotal, spherical, ribbon, modular, and compatible
unitary structures add further data and predicates.

A TQFT claim is a later typed construction. It includes dimension,
tangential/framing structure, anomaly and invertible-sector information, and a
construction or axiomatic definition. A modular category does not become an
unqualified TQFT record through an implicit cast.

Likewise, a microscopic Hamiltonian proposal and finite numerical evidence are
different scientific objects. Exact categorical consistency does not prove a
lattice realization, and numerical compatibility does not prove category
coherence.

The maintained type boundaries are specified in
[Theory and realization contracts](THEORY_AND_REALIZATION_CONTRACTS.md).

## Category discovery proposition

Exact mathematical requirements do not determine an affordable construction or
completion strategy. Category research includes inventing and revising ansatze,
bases, decompositions and algorithms, using the package's qualified tools to test
them. LLM reasoning is a research method, not evidence of correctness or an assumed
advantage. The [theory package boundary](ARCHITECTURE.md#theory-package-boundary)
supports that open research and independent mathematical calls.

The complete-category acceptance path within that research loop is:

```text
method-labelled untrusted proposal
  -> cheap exact necessary rejection
  -> construction or necessary completion to complete exact N/F or N/F/R
  -> qualified canonical exact verification
  -> scoped identity/equivalence where computed
  -> content-bound retained evidence
```

For the first braided pilots, a positive terminal requires complete exact
`N/F/R`. A family name, symmetry parameter, based ring, ansatz, partial table,
model response, or numerical seed remains a proposal until deterministic code
materializes any missing data and the exact verifier accepts the complete
asserted profile. Already complete supplied data need no missing-data solve.
Complete verified N/F or N/F/R can be retained with identity unresolved; this
does not establish distinctness, novelty or a physical TQFT.

This strict terminal boundary is compatible with nonexhaustive discovery.
The scientific focus is symmetry/structured construction with an LLM category
proposer, including high rank and fusion multiplicity greater than one.
Low-rank known examples calibrate the mathematics; they are not the final
discovery objective. A compact exact construction or a useful restricted
ansatz can reach a complete witness without enumerating all rings or solutions.
Rank and multiplicity alone imply neither difficulty nor novelty.

## Two search coordinates

The project uses two complementary coordinates.

### Bounded-enumeration/coverage coordinate

Enumerate based rings inside a declared finite rank/multiplicity window, solve
their categorical equations, verify every complete output, and quotient the
verified presentations. This coordinate can support a genuine finite-window
exhaustiveness claim, but generic pentagon solving and gauge quotienting become
expensive quickly.

### Symmetry coordinate

Propose a structured construction, exact formula/program or a point in a
declared family. Construct complete data and verify the selected output.
Structure may reduce a difficult completion to a smaller exact problem;
parameter search alone is not the definition of this coordinate. Coverage,
if claimed, remains relative to the declared family and assumptions.

The coordinates have complementary claims, not equal current resource
priority. The theory development focus is a framework for symmetry plus LLM
high-rank/multiplicity research. Studies expose capability gaps and qualify
tools; their scientific agendas are not additional framework-release duties.
Bounded enumeration remains useful for controls, local problems and explicit
coverage questions. Both use the same complete verification/evidence boundary;
an identity claim additionally needs its scoped exact comparison. Finding one
category does not require classifying the surrounding domain.

## Proposal methods

Deterministic enumeration, an LLM, GAP, literature-informed heuristics, and a
human are replaceable proposal methods inside either coordinate. Proposal
origin is retained for evaluation but is not consumed as validity evidence.

An LLM may propose complete data, compact exact generators, structured ansatze,
mathematical reductions or experimental algorithms. Its usefulness is an
empirical question, not an assumed advantage or a fixed parameter-only role.
It does not remove the complete-data/proof obligations. Candidate-specific
method research can improve completion and verification through justified
structure, field/gauge choice or certificates. Experimental code cannot certify
itself; see the [research boundary](design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research).
Its allocation follows complete verified and distinct-identity yield, cost and
failures; no permanent percentage is assumed.
Before assigning model slots, measure the deterministic orbit and cheap-
invariant floor. A finite family whose deterministic arm already saturates the
slot-level identity-yield ceiling is a control, not an informative LLM
proposal question.

GAP is useful for finite groups, characters, cohomology, orbits, and
representations. It is not assumed to replace a generic symbolic pentagon
solver or the canonical exact verifier.

See [Candidate search design](CANDIDATE_SEARCH_DESIGN.md).

## Exact verification

Exact verification evaluates the declared equations on a frozen complete
presentation using exact rational/algebraic arithmetic. A verifier result is
scoped by:

- exact subject bytes;
- profile and proposition version;
- coordinate conventions and field/root encoding;
- source/runtime implementation binding required by the claim; and
- complete predicate/coordinate accounting.

One qualified canonical verifier checks every ordinary candidate. Independent
implementations qualify the verifier or supply additional evidence for a
claim-selected assurance profile. A fresh same-implementation replay checks
persistence and causality but is not algorithmic independence.

A positive verifier result is not a novelty or census result. Identity and
equivalence must still account for presentation relabelling and gauge at the
declared scope. External comparison is separate again.

## Symbolic computation and performance

Generic associator solving is symbolic polynomial computation, not ordinary
numerical linear algebra. Gröbner-basis cost may grow sharply with variables,
degrees, coefficient fields, localization, and monomial order. CPU liveness
alone does not reveal how close a symbolic call is to completion.

Performance work therefore freezes an exact workload and its expected
scientific projection, exposes meaningful internal phases or basis/queue/degree
movement, and compares complete mathematical results, assumptions and accounting
after the optimization. Byte equality is required where bytes are the contract,
not for every internal arithmetic representation. Qualified sufficient
reductions must check all premises and cover the full asserted proposition;
they need not execute every unreduced equation individually. A
backend failure or resource limit is an algorithmic observation, not a category
nonexistence proof.

## Identity, classification, and novelty

Keep these questions distinct:

1. Are these exact presentation bytes identical?
2. Are two presentations related by the declared relabelling/gauge action?
3. Do they represent the same category under the selected identity contract?
4. Is a finite selected set completely partitioned?
5. Is the family completely covered?
6. Is the category unmatched in a named external snapshot?
7. Is a broader scientific novelty claim justified?

Evidence for an earlier item does not imply a later one. In particular, one
positive or negative pair is not a quotient, and a database mismatch is not
global novelty.

## Reference examples and discovery

Known categories are used to validate constructors, complete-coordinate
accounting, exact verification, identity, mutation resistance, and retained
evidence. Passing known controls is necessary instrument qualification; it is
not discovery.

A complete-category success is counted only after the declared proof boundary.
Partial constructions, useful methods, exact obstructions and failures can
already be scientific research outputs without becoming accepted categories.
External comparison can measure coverage and scoped novelty without providing
answers to a source-blind proposer. The external benchmark is valuable but does
not block trial search development.

## From category to realization

Once a category has the required exact profile, a qualified construction or
explicitly scoped physical interpretation may supply a TQFT target. It states which
topological data, symmetry action, anomaly, boundary/defect content, and
observable conventions a Hamiltonian is intended to reproduce.

General lattice models are the primary realization and framework design
route. Coupled-wire constructions, continuum many-body models including
fractional quantum Hall candidates, and topological action presentations
remain complementary scientific outputs. They may yield independently useful
results and inform lattice proposals; producing a lattice counterpart is not
a prerequisite for retaining their own scoped claims.

Distinguish a continuum many-body Hamiltonian whose IR is under investigation
from a topological action that presents the proposed IR theory. A wire or
continuum model needs evidence appropriate to its physical realization claim;
an action presentation needs a checked relation to its typed TQFT. Neither
inherits evidence for an associated lattice model without a justified bridge.
The early designs retained these construction and presentation streams in
[ADR 0004, Sections 3--5](decisions/0004-tqft-boundary-and-realizations.md)
and [ADR 0005, Sections 1 and 4](decisions/0005-realization-production-topology.md).
Their historical staging does not set the current execution order.

One realization study binds that fixed target, an explicit Hamiltonian or
family, microscopic constraints, parameter and finite-system scope, testable
predictions, and competing explanations. It can start from a suitable target
without waiting for category classification or external comparison to finish.
A parameter point is a valid initial question; stability over a region is a
separate stronger proposition.

Full-chain automation aims to advance these studies to scientifically valuable
points for human assessment and guidance, including promising candidates,
scoped adverse findings and consequential choices. The
[lattice research design](design/lattice-proposer.md#scientific-progress-and-expert-intervention)
separates recognizing a useful lead from confirming a phase. A closed search
loop or zero human intervention is not an independent scientific objective.

The relation is many-to-many: one target can have several physical realizations,
one Hamiltonian family can support different phase hypotheses in different
regions, and several mechanisms can explain aspects of the same model. A model
family therefore has no single authoritative category label. Category and
symmetry search remain complementary mathematical coordinates; construction
routes and numerical methods are separate choices within the physical study.

Model specification, implementation conformance, numerical solution,
observable extraction, and physical interpretation have distinct verification
obligations. Numerical studies retain raw data, finite-size assumptions,
analysis choices, uncertainty, and competing interpretations. Their
conclusions do not inherit the epistemic status of exact category verification.
Finite-size deviations are interpreted under the predictions' applicability
conditions, rather than requiring an arbitrary cluster to equal a TQFT.

Target information and theoretical mechanisms guide lattice proposal and
separate target-aware comparison. The numerical role receives the physical
Hamiltonian and conditions, without preset target answers; it develops its
own hypotheses from general knowledge and observations. Expected features
cannot substitute for measured ones or repair unfavorable observations.
Preserve adaptive selection history and separate exploratory feedback from
confirmation. A model can be characterized without a target, and a mechanism
can fail while the model remains viable.

Numerical verification is staged by computational cost: definition and
applicability checks, calibrated small-system screens, then selected more
expensive computations addressing unresolved questions. The actual order
depends on model, method, and resources. Screening success does not establish
the full realization claim; unavailable execution resources do not refute it. The
contract must support this progression without making every expensive
observation mandatory for every candidate.

Evidence distinguishes support direction, identification within the tested
hypotheses, robustness to analysis choices, and data adequacy. Supporting a
different legitimate TQFT is a scientific output: it requires affirmative
evidence for that interpretation, not merely a mismatch with the intended
target. A best match in a finite collection need not be an adequate match or
a unique identification. Missing data, unresolved alternatives, gapless or
symmetry-breaking explanations, and operational failures remain explicit.
Evidence for a topological sector coexisting with gapless modes is narrower
than evidence that a pure TQFT describes the entire low-energy theory.

Known constructions and generic-model search are complementary methods.
Construction anchors, few-body and local-space simplification, comparisons
between independent realizations, and tests of mechanism-guided versus direct
proposal are retained research questions. Experimental platforms are declared
restrictions of selected studies. Connecting theory, numerics, and experiment
is a confirmed knowledge-base objective; an experimentally implemented model
is not required for every lattice study. Distinguish the physical system, the
actual preparation/control/readout, and the proposition tested. Preparing a
state, simulating dynamics, measuring a response, and testing a Hamiltonian's
low-energy phase are different achievements, including on the same device.

Real-material studies will need their own material-to-effective-model
evidence. A later version may connect DFT with strong-correlation numerical
methods for that purpose; designing or implementing that chain is outside the
current version. Quantum-simulator studies instead need a checked relation
between the intended model or operation and the implemented controls and
measurements. Analog, digital, and combined implementations do not by
themselves specify which scientific claim was tested. The
[experimental knowledge requirements](KNOWLEDGE_BASE_AND_GOVERNANCE.md#16-experimental-connections-and-future-material-extension)
preserve these distinct paths without enlarging the physical lattice contract.

The [realization design](design/realization-protocol.md) develops these
requirements while leaving concrete protocols and interfaces for incremental
confirmation. Small-system ED provides valuable spectral, sector and geometry
evidence for its finite problem and an independent reference for DMRG.
ED before DMRG is a useful research route; applicable prior ED evidence can
be reused without requiring a new ED solve before each DMRG operation.
The [numerical research contract](design/first-round-numerical-protocol.md#research-scale-method-choice-and-stopping)
separates method selection from implementation qualification. The
[roadmap](ROADMAP.md) owns development order and release scope.

## Scientific nonclaims

The repository being executable does not imply:

- a new category has been discovered;
- a selected family or finite rank is completely classified;
- all external databases have been reproduced;
- a category is novel;
- a public database is released; or
- a microscopic realization has been established.

Every such claim requires its own frozen scope, terminal evidence, and review.
