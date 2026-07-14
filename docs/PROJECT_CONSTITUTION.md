# Project Constitution

## Status and purpose

This document defines the durable scientific and engineering principles of the
project. Architecture, schemas, workflows, and release decisions must be
consistent with it. It is intentionally more stable than any implementation.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are
normative.

## Mission

The project will build an extensible scientific system that:

1. proposes and searches for categorical candidates, initially through
   fusion-rule discovery and bosonic unitary modular tensor category (UMTC)
   profiles, then uses registered typed constructions to propose TQFTs without
   identifying a category with an unspecified field theory;
2. verifies or refutes precisely stated consistency claims using exact,
   symbolic, replayable computation, and generates the corresponding exact
   topological data;
3. attempts to propose lattice-model realizations of theories satisfying a
   declared exact profile and assesses them with reproducible numerical
   evidence; and
4. preserves the information needed for a later material-proposal layer,
   without implementing material discovery in the current project phase.

The long-term product is not merely a pipeline. It is a continuously extensible,
callable, queryable, human-readable scientific knowledge base containing
candidates, proofs, refutations, unresolved questions, topological data,
constructions, lattice proposals, numerical evidence, relations, and their
full histories.

## Priority order

When goals conflict, decisions SHOULD follow this order:

1. scientific soundness and precise claim semantics;
2. preservation of evidence, provenance, and auditability;
3. reproducibility and independent replay;
4. extensibility of the scientific ontology;
5. coverage of the theory and realization spaces;
6. computational performance;
7. developer and user convenience.

Performance or convenience MUST NOT silently weaken a scientific claim.

## Foundational principles

### 1. Explore broadly; accept conservatively

Candidate generation MAY be exhaustive, constructive, heuristic, stochastic,
numerical, human-guided, or LLM-assisted. A proposal's origin provides no
scientific authority. Formal catalog claims require evidence appropriate to
their stated epistemic class.

### 2. Proposers and authorities are separate

Searchers, LLMs, humans, numerical solvers, and large symbolic solvers MAY
produce candidates, witnesses, analysis plans, and conjectures. They MUST NOT
be trusted merely because they produced them.

Authoritative outcomes MUST be produced from declared artifacts by released,
versioned procedures. A candidate-specific program written ad hoc for a single
claim is exploratory until it has passed the same promotion process as any
other trusted project component.

### 3. Each kind of claim has its own epistemic standard

The project MUST distinguish at least the following:

- **categorical consistency:** an exact claim about a based ring, fusion,
  braided, ribbon, modular, or other categorical profile;
- **typed TQFT construction:** an exact claim with explicit spacetime dimension,
  tangential structure, anomaly/invertible data, and construction premises;
- **Hamiltonian implementation conformance:** whether an implementation
  faithfully represents a canonical Hamiltonian specification;
- **lattice realization:** an evidence-based numerical inference about a
  low-energy phase;
- **novelty or completeness:** a claim relative to explicit catalog,
  equivalence, search, and bound snapshots;
- **material realization:** a future, multi-layer evidence claim.

The word `verified` MUST NOT be used without stating what proposition was
verified, against which profile, by which method, and with which evidence.

### 4. Exact consistency means exact symbolic checking

Formal categorical and typed-TQFT construction decisions MUST use exact
mathematical representations and exact equality. Fusion coefficients are exact integers; algebraic data such
as \(F\), \(R\), \(S\), and \(T\) must be represented in declared exact fields
with the necessary embeddings and conjugation structure.

Floating-point tolerances MUST NOT establish an algebraic identity. Numerical
search and algebraic reconstruction MAY propose an exact witness, but all
required equations must then be checked again exactly. Failure of an exact
backend MUST NOT silently fall back to approximate verification.

The strict machine-exact view is non-overridable: it accepts only evidence
replayed by a released exact checker or formal proof kernel. A human proof or
literature assertion remains in a reviewed/curated view until translated into
such evidence and replayed as a new claim; ordinary view policy cannot waive
this boundary.

An exact verdict is always relative to a versioned acceptance profile and its
formalized axioms. Unsupported structures must be reported as unsupported, not
approximated or guessed.

### 5. Proof, refutation, and unresolved status are equally valuable

The database MUST preserve positive, negative, and open knowledge. A
refutation MUST state the precise proposition and its quantifier scope. For
example, disproving a supplied \(F\)-symbol presentation does not prove that no
categorification of the fusion ring exists.

Solver failure, resource exhaustion, and absence of a found witness are not
proofs of nonexistence. A global negative claim requires a replayable
obstruction, unsatisfiability certificate, or coverage certificate appropriate
to its scope.

Failed and refuted candidates MUST NOT be discarded merely because they do not
enter a profile-qualified theory view. They are scientific results and useful
search constraints.

### 6. Verification is multidimensional, not a Boolean or a mutable rank

Verification state MUST be represented by atomic claims and versioned profiles,
not by a single editable `verified` field. Fusion-ring axioms, pentagon,
rigidity, sphericality, hexagon, unitarity, modularity, spin structure, and
other predicates can have independent outcomes.

Profiles form a dependency graph rather than one universal linear ladder.
Modular, slightly-degenerate ribbon, unitary super-modular, typed spin-TQFT,
nonunitary, and future profiles may share predicates without having identical
acceptance criteria. A TQFT profile cannot be issued before its dimension,
tangential structure, anomaly, and construction contract are registered.

Human-readable verification summaries MUST be derived from underlying claims
by a versioned aggregation policy.

### 7. Lattice realization is numerical evidence, not exact proof

Except for separately supplied exact constructions, lattice realization claims
are numerical. The system MUST NOT present finite-size numerical evidence as a
mathematical proof that a model realizes a target TQFT in the thermodynamic
limit.

Some numerical operations can be deterministic and replayable, but the
interpretation of finite data is generally not uniquely determined. Choices of
scaling ansatz, fitting window, sector identification, competing hypotheses,
and observable sufficiency carry assumptions. These assumptions MUST be
explicit artifacts.

The system MUST be able to report ambiguity, conflicting evidence,
analysis-sensitivity, insufficient data, and out-of-scope cases. Abstention is a
successful scientific outcome when the evidence does not support a stronger
claim.

### 8. Separate specification, computation, inference, and interpretation

The following objects MUST remain distinguishable:

\[
\text{model specification}
\ne
\text{compiled implementation}
\ne
\text{raw numerical data}
\ne
\text{observable estimate}
\ne
\text{extrapolation}
\ne
\text{physical interpretation}.
\]

Likewise, an exact witness candidate is not an accepted certificate until it
passes the relevant checker.

### 9. Artifacts are authoritative; prose is explanatory

Scientific inputs, evidence, and decisions MUST have canonical machine-readable
representations. Human-readable pages, plots, and LLM explanations are views of
those artifacts, not parallel sources of truth.

Every derived artifact or claim MUST declare its dependencies so that it can be
replayed, invalidated, and regenerated.

### 10. Prefer generic engines and declarative scientific inputs

Candidate-specific verifier code and one-off Hamiltonian implementations create
uncontrolled trust paths. The project SHOULD express candidates, certificates,
Hamiltonians, run plans, and analyses as typed declarative artifacts processed
by generic, versioned engines.

If a new scientific primitive cannot be represented, the system SHOULD fail
closed and begin a reviewed extension process. It MUST NOT silently inject
unreviewed executable code into an authoritative workflow.

### 11. LLMs are useful but non-authoritative and replaceable

LLMs MAY propose candidates, suggest witnesses and Hamiltonians, plan analyses,
identify competing hypotheses, diagnose failures, and explain structured
results. An LLM MUST NOT be the sole logical basis for an exact verdict or the
sole evaluator of numerical evidence.

A formal claim must remain replayable after removing the LLM that helped create
it. LLM-generated code MAY enter the released system only through the same
specification, review, testing, and versioning gates as code from any other
source.

### 12. Database-centered, append-only scientific memory

The durable architecture is:

\[
\text{immutable artifacts}
+\text{ append-only claims and events}
+\text{ versioned derived views}.
\]

Knowledge is revisable, but history is not silently rewritten. Corrections use
new versions, supersession, dispute, retraction, or tombstone events. Prior
claims and the evidence that supported them remain inspectable.

### 13. Mathematical identity and presentation identity are distinct

A presentation with labels, bases, and gauge choices is not automatically the
same database object as the mathematical theory it may represent. Content
identity, relabeling equivalence, gauge equivalence, braided equivalence, Morita
equivalence, and Witt equivalence are distinct relations.

The system MUST NOT merge theories solely because selected invariants, such as
modular data, agree. Unproved equivalence is represented as an open claim.

### 14. Determinism where possible; explicit uncertainty where unavoidable

Exact checkers and canonical transformations SHOULD be deterministic. Numerical
runs SHOULD be reproducible under their stated execution policy. Scientific
inference MUST expose uncertainty and sensitivity instead of hiding them behind
a deterministic-looking label.

The system may define deterministic procedures for a frozen analysis
specification, but it MUST NOT confuse procedural reproducibility with a
universal, assumption-free phase classifier.

### 15. Human judgment is data, not an invisible override

Humans MAY add proofs, refutations, literature assertions, reviews, disputes,
curation decisions, and workflow labels. These additions MUST record authorship,
scope, rationale, evidence, review status, and time.

Machine-generated claims MUST NOT be edited in place to reflect human judgment.
Conflicting human and machine claims coexist and yield an explicit conflict or
quarantine state until resolved.

Computed, curated, and workflow labels MUST remain distinguishable. Free-form
tags MUST NOT silently participate in formal verification logic.

### 16. Dynamic collections are versioned scientific objects

Conformance suites, regression suites, benchmarks, proposal archives,
profile-qualified and refuted catalog snapshots, and realization libraries
will change. Every published collection or catalog snapshot MUST be represented
by an immutable, versioned manifest. Live catalog views and operational work
queues are derived objects rather than silently mutable scientific collections.

For test suites, benchmarks, and other policy-governed collections, a permitted
addition, exclusion, correction, or reclassification creates a new snapshot and
an auditable event. The proposal archive is inclusion-only: later retraction,
supersession, tombstoning, or unavailability does not remove historical
membership. Catalog membership changes only after claims or a versioned view
policy change and the view is re-derived; it is never hand-edited. Historical
scores and claims remain bound to the snapshot on which they were produced.

Benchmarks measure capability under a declared snapshot; they are not truth and
must not be silently tuned around the system being evaluated.

### 17. Narrow implementation, extensible ontology

The first complete categorical path MAY target bosonic UMTCs and a small exact
benchmark corpus. A separate construction claim is required before presenting
that result as a TQFT. Core identities and schemas MUST nevertheless make theory class,
tangential structure, transparent sector, semisimplicity, unitarity, enrichment,
and evidence type explicit rather than hard-coding their initial values.

Expansion occurs through versioned profiles, artifact types, relations, and
backends. New capability MUST NOT weaken the meaning of previously issued
claims.

### 18. Completeness and novelty are always scoped

The project MUST NOT make unqualified claims to contain all TQFTs or to have
found an absolutely new theory. A completeness claim specifies theory profile,
rank or complexity bounds, search space, search version, and coverage evidence.
A novelty claim specifies the catalog snapshot and equivalence procedure against
which novelty was assessed.

## Execution principles

### Semantic contract before implementation

Before implementing a scientific capability, define:

- its canonical input and output artifacts;
- the exact proposition or evidence question it addresses;
- its trust boundary and epistemic class;
- success, refutation, unresolved, unsupported, and operational-error behavior;
- provenance and dependency requirements; and
- schema and policy versioning behavior.

### Vertical slices before scale

The project SHOULD first complete small end-to-end paths through artifacts,
engines, claims, database views, and replay. Search breadth and computational
scale come after the semantic and trust boundaries work on known fixtures.

### No silent fallback or omission

Approximation, missing checks, omitted observables, changed thresholds, and
unsupported fields MUST be visible in the output. An incomplete run cannot be
promoted by silently lowering its acceptance profile.

### Promotion gates for trusted code and scientific primitives

Code or a new primitive becomes part of an authoritative path only after:

1. an independent semantic specification exists;
2. positive, negative, and edge-case conformance tests exist;
3. relevant metamorphic or property tests exist;
4. independent or differential checking is used where feasible;
5. its limitations and unsupported cases are documented; and
6. a released version can be identified and replayed.

The origin of code--human, LLM, or generated--does not alter these gates.

### Every claim is replayable

Formal claims MUST bind to the content hashes of their inputs and evidence, the
relevant profile and policy versions, the engine version, and sufficient
execution provenance. If a claim cannot be independently replayed, it remains
exploratory or externally asserted and must be labeled accordingly.

### Every bug becomes knowledge

A correctness bug in an authoritative component requires:

- a minimal regression artifact;
- identification of affected claims and derived artifacts;
- evidence invalidation or policy-coverage change without historical deletion;
- revalidation under the corrected release; and
- an entry in the living risk register when the failure mode is general.

### Analysis choices are frozen before authoritative execution

For confirmatory evidence, target and competing-hypothesis snapshots,
Hamiltonian/parameter selection, numerical analysis specifications, stopping
rules, acceptance metrics, uncertainty models, and evidence/aggregation policies
MUST be fixed before examining the held-out validation result. Adaptive or
post-hoc work remains allowed only with the complete selection history and an
exploratory label unless a registered selective-inference procedure accounts
for it.
Alternative reasonable analyses MUST be retained rather than choosing only the
most favorable output.

### Manual actions are auditable events

Manual ingestion, exclusion, relabeling, review, benchmark promotion, dispute,
and retraction MUST be expressed as typed operations with provenance. Direct,
unlogged mutation of published scientific records is forbidden.

## Current scope boundary

The current project phase includes categorical candidate search, exact
categorical checking and refutation, typed TQFT construction claims, exact
topological-data generation, knowledge-base management, lattice-model proposal,
implementation conformance, and numerical evidence assessment.

It does not currently include material database search, ab initio electronic
structure, synthesis feasibility, experimental ranking, or final material
proposals. The architecture SHOULD retain optional extension points for
symmetry enrichment, microscopic degrees of freedom, responses, parameter
regions, and experimental signatures needed by that future layer.

The project also does not promise a universal deterministic classifier for the
phase of an arbitrary finite lattice dataset, nor a complete enumeration of all
TQFTs without a declared finite scope.

## Definition of done for a scientific feature

A scientific feature is complete only when it has:

- canonical, versioned input and output artifacts;
- an explicit claim and trust model;
- positive and negative fixtures;
- at least one relevant property or metamorphic test;
- explicit unresolved and unsupported behavior;
- provenance and dependency tracking;
- an independent replay path;
- database ingestion and query semantics;
- a migration or compatibility policy; and
- documented risks and limitations.

## Governance of this constitution

Changes to this document require an explicit rationale, review, and versioned
history. A change MUST state whether it alters the meaning of existing claims.
If it does, affected profiles and derived database views must receive new
versions; historical claims remain interpretable under the prior constitution
and policy versions.
