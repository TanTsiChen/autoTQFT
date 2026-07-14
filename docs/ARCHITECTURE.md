# Architecture

## 1. Architectural intent

This document defines the logical architecture and scientific trust boundaries
of the project. It deliberately does not select a database product, symbolic
algebra system, numerical library, workflow engine, or user-interface stack.
Those are replaceable implementation choices.

The architecture is **artifact-first** and **database-centered**. Search,
verification, derivation, lattice proposal, numerical simulation, and human or
LLM curation are producers and consumers of a persistent scientific knowledge
base. They are not a single irreversible pipeline.

The three project horizons are:

1. discover and exactly establish or refute candidate TQFT structures;
2. propose and numerically assess one or more lattice realizations; and
3. support a future material-proposal layer without implementing it now.

## 2. High-level planes

The system is divided logically into four planes.

### Proposal and planning plane

This plane explores possibilities. It includes exhaustive enumerators,
construction-based generators, constraint solvers, stochastic search, humans,
and LLM agents. It proposes theory candidates, exact witnesses, lattice
Hamiltonians, numerical run plans, competing hypotheses, and analysis plans.

Everything produced here is untrusted until processed by an appropriate
authority. Proposal methods may be nondeterministic.

### Scientific computation plane

This plane contains versioned generic engines:

- exact categorical and typed-TQFT construction/refutation checkers;
- exact topological-data derivation;
- equivalence and construction checkers;
- Hamiltonian validation and compilation;
- numerical simulation and observable extraction; and
- deterministic execution of declared analysis specifications.

The plane produces structured results and evidence. It does not receive
scientific authority merely from being computational; the claim type and trust
level depend on the engine and artifact contract.

### Knowledge plane

This plane stores immutable artifacts, scientific entities and presentations,
append-only claims and events, profiles and ontologies, relations, collection
snapshots, dependency information, and derived views. It is the durable center
of the project.

### Access and presentation plane

This plane exposes typed programmatic interfaces, structured queries, graph
navigation, human-readable theory dossiers, mathematical rendering, provenance
views, and reports. It does not create a second source of scientific truth;
pages and reports are rendered from knowledge-plane records.

## 3. Trust model

### 3.1 Trust is attached to a claim path, not an actor

Humans, LLMs, symbolic solvers, and numerical algorithms can all make mistakes.
The system therefore attaches authority to a declared proposition, artifact
chain, profile, checker, and evidence--not to the identity of the proposer.

### 3.2 Trusted exact path

For a closed, formalized verification task, the authoritative path is:

\[
\text{canonical exact presentation}
\rightarrow
\text{candidate certificate}
\rightarrow
\text{versioned exact checker}
\rightarrow
\text{atomic claims and residues/certificates}.
\]

The checker must operate without an LLM at runtime. Large solvers may synthesize
witnesses or infeasibility certificates, but a smaller checker should validate
their outputs wherever a checkable certificate form exists.

Determinism alone is insufficient: a deterministic checker can contain a bug.
Trust is strengthened by conformance suites, corrupted fixtures, metamorphic
tests, differential implementations, auditability, and eventual formalization
of the smallest critical kernel.

### 3.3 Numerical evidence path

The lattice path has two different questions:

1. **Implementation conformance:** did the compiler/backend implement the
   declared Hamiltonian and geometry correctly?
2. **Physical inference:** do finite numerical data support the claim that the
   model realizes the target TQFT?

The first admits strong deterministic checks. The second is an evidence
assessment with explicit assumptions and uncertainty. Running a frozen analysis
procedure deterministically does not make its thermodynamic interpretation a
proof.

### 3.4 Human and LLM boundary

Humans and LLMs may submit typed proposals, annotations, reviews, proof or
refutation artifacts, disputes, and curation operations. They may not mutate a
machine claim in place or directly confer a machine-exact status. A natural
language assertion remains a human- or LLM-sourced claim until it is connected
to an accepted evidence path.

## 4. Scientific dependency graph

The graph deliberately contains content-addressed artifacts, immutable ledger
records, and derived views; node type determines storage semantics. Arrows denote
declared dependencies, not necessarily a fixed execution order. Branches and
multiple parents are expected.

```text
SearchScope / ConstructionSpec / ProvenanceRecord
                         |
                         v
                  TheoryProposal
                         |
                         v
       CategoricalPresentation (partial or complete)
              /                         \
             v                           v
      witness synthesis        identity/equivalence proposal
             |                           |
             v                           v
      WitnessCandidate            EquivalenceProposal
             |                           |
             v                           v
 PresentationAssemblySpec         exact relation checker
             |                           |
             v                           v
 new completed CategoricalPresentation  EquivalenceCertificate
             |                           |
             v                           |
       exact profile checker              |
             |                           |
             v                           |
      ExecutionRunRecord                  |
        /             \                   |
       v               v                  |
ProofCertificate   RefutationCertificate  |
       \               /                  /
        \             /                  /
         v           v                  v
                   ScientificClaim
                    /             \
                   v               v
          TopologicalData    profile/catalog views
                   |
                   v
       ScientificClaim (structured exact value)
                   |
                   v
          profile/catalog views

Profile-qualified CategoricalPresentation + ConstructionSpec
                           |
                           v
              exact construction checker
                           |
                           v
                 TQFTPresentation
                           |
                           v
          ScientificClaim (typed TQFT construction/profile)

Profile-qualified TQFTPresentation + RealizationTargetSpec + TopologicalData
                           |
                           v
              RealizationSearchSpec
                           |
                           v
                 HamiltonianProposal
                           |
                           v
                    HamiltonianSpec
                     /            \
                    /              \
       implementation checker    compiler(s)
                    |              |
                    v              v
 ImplementationConformanceReport  CompiledHamiltonian
                    |              |
                    v              |
  ScientificClaim(s) for scoped    |
  implementation propositions      |
                    \              /
                     v            v
                 NumericalRunSpec
                           |
                           v
          ExecutionRunRecord (numerical simulation)
                           |
                           v
                  RawNumericalRun
                 /          |          \
                /           |           \
      ExtractorSpec  ExtractorSpec  ExtractorSpec
             |             |             |
             v             v             v
       ObservableEstimate(s)
                 /          |          \
                /           |           \
        AnalysisSpec  AnalysisSpec  AnalysisSpec
             |             |             |
             v             v             v
         AnalysisResult(s)
                 \          |          /
                  \         |         /
                   v        v        v
                 EvidenceAssessment
                         |
                         v
             ScientificClaim(s)
       (registered realization propositions)
```

Every artifact or ledger-record node can be registered independently if its
dependencies and provenance are available; catalog views are rebuilt rather
than ingested as truth. Multiple exact presentations may refer to one proposed
theory entity; multiple analyses must be able to consume the same raw numerical
run; and one TQFT may have zero, one, or many lattice realization claims. Every
executable edge creates an `ExecutionRunRecord`, even where the diagram omits it
for readability.

### Future material extension

The current architecture reserves, but does not implement, the following path:

```text
TheoryEntity + PhysicalEnrichment + LatticeModelRecord
                            |
                            v
                MaterialSearch/ConstraintSpec
                            |
                            v
                   MaterialCandidate
                            |
                            v
              MaterialRealizationEvidence/Claim
```

The current `RealizationTargetSpec` already records the physical structure
needed to define a lattice target, including local particle class, dimension,
chirality, anomaly, and symmetry scope. Future `PhysicalEnrichment` adds
material-facing detail such as crystalline realization, microscopic charges,
filling constraints, energy scales, response data, and preparation conditions.
Neither belongs in the core categorical verifier.

## 5. Core scientific modules

### 5.1 Theory candidate search

**Responsibility:** enumerate or propose fusion rules and richer categorical
presentations under a declared `SearchScope`, and separately propose typed TQFT
constructions when their required input profiles are available.

**Inputs:** theory profile, bounds, construction constraints, known positive and
negative knowledge, search strategy, and provenance.

**Outputs:** `TheoryProposal` and, where possible in the initial lane, a canonical
`CategoricalPresentation`. A `TQFTPresentation` is a later typed construction
output, never a rename of the category.

Search completeness is a separate `ScientificClaim` with a registered coverage
proposition and, when exact, a `CoverageCertificate`. A heuristic search must
not present failure to find a candidate as exhaustive nonexistence.

### 5.2 Witness synthesis

**Responsibility:** find exact \(F\), \(R\), duality, pivotal, spherical, ribbon,
spin, or other structure data required by a selected profile.

Numerical solving and integer-relation reconstruction are allowed discovery
tools. The module outputs an exact `WitnessCandidate`, never an accepted
verdict. A deterministic assembler then combines the partial
`CategoricalPresentation`, witness, and `PresentationAssemblySpec` into a new
immutable completed presentation with explicit provenance. The exact checker
rechecks that output independently; it never treats assembly success as profile
proof.

### 5.3 Exact consistency and refutation checker

**Responsibility:** evaluate atomic predicates of a versioned profile using exact
arithmetic.

For the initial semisimple categorical lane, predicates include the complete
`FusionCategoryPresentationSpec@v1` contract defined in
[THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md), then
applicable extensions such as:

- based-ring unit, duality, nonnegative integrality, associativity, and
  Frobenius reciprocity;
- unit and triangle constraints;
- pentagon equations;
- rigidity and evaluation/coevaluation consistency;
- pivotal and spherical consistency;
- hexagon and braiding constraints;
- ribbon and balancing relations;
- supplied unitary-structure validity or the distinct existential
  unitarizability proposition;
- target-dependent transparent-sector and nondegeneracy conditions; and
- typed TQFT-construction premises in a separate construction checker.

The exact representation must declare a common number field or compatible exact
domains, a chosen complex embedding when needed, and exact conjugation. Complex
algebraic numbers cannot be identified solely by decimal approximations.

The checker records orthogonal status axes rather than one mixed enum. The
scientific outcome is `PROVED`, `DISPROVED`, or `UNRESOLVED`; run status,
applicability, evidence validity, current-policy coverage, and agreement are
recorded separately according to [CORE_MODEL.md](CORE_MODEL.md) and
[SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md).
Failure output should contain a minimal or localized exact counterexample
whenever possible, such as equation indices and a nonzero residue.

The checker distinguishes:

- refutation of a supplied presentation;
- violation of a stronger target profile by an otherwise valid weaker object;
- a global obstruction to any completion;
- a certified unsatisfiable completion problem; and
- a negative exhaustive search within declared bounds.

### 5.4 Topological-data engine

**Responsibility:** derive exact observables and structural invariants only from
profile-qualified exact data.

Potential outputs include quantum dimensions, total quantum dimension,
topological twists, modular matrices, multiplicative central charge, fusion
representations, Frobenius--Schur indicators, mapping-class-group data,
link/manifold invariants, transparent center, condensable algebras, boundaries,
defects, and autoequivalences.

The database stores finite primitive data and computation specifications; it
need not eagerly enumerate infinite families of observables. Each datum uses a
registered type with prerequisite profiles, normalization, embedding,
orientation/framing convention, ambiguity group, and allowed numerical
consumers as required by
[THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md).
Derived data retain exact representations and are accompanied by a
`STRUCTURED_VALUE_ASSERTION`; decimal renderings are presentation-only.

For every selected categorical/TQFT profile or `RealizationTargetSpec`, a
versioned `TopologicalDataRequest` declares required and optional datum types.
A `TopologicalDataManifest` links each item to its artifact and structured-value
claim or to an explicit applicability/run/open state. Separate coverage claims
state whether the request is merely accounted for or every required value is
available; “relevant data complete” is never inferred from a nonempty bundle.

### 5.5 Identity, equivalence, construction, and novelty

**Responsibility:** keep presentation identity separate from mathematical
equivalence, and record theory relations with evidence.

Relation types may include:

- relabeling and gauge equivalence;
- monoidal, braided, Morita, or Witt equivalence;
- mirror or Galois conjugation;
- Deligne product or stacking;
- Drinfeld center;
- gauging or equivariantization;
- anyon condensation; and
- realization by a continuum or lattice construction.

Equal content hashes imply identical artifacts. Stronger mathematical
equivalences require claims and, where possible, certificates. Agreement of
\(S,T\) or another incomplete fingerprint does not authorize merging.

Novelty is evaluated relative to a named catalog snapshot and an explicit set
of equivalence procedures. It can remain unresolved.

A constructed `TQFTPresentation` enters the lattice plane only after
`TypedTQFTConstructionProfile@v1` proves its required type fields, construction
premises, exact output relation, and anomaly/invertible conventions. A later
backend-specific `LatticeRealizationAdmissionProfile` also checks the
`RealizationTargetSpec`, topological-data coverage policy, and applicability.
Neither admission claim asserts that a lattice realization exists.

### 5.6 Lattice realization proposal

**Responsibility:** attempt to produce and rank Hamiltonian candidates for a
typed `RealizationTargetSpec` using known constructions, search, optimization,
humans, or LLMs. A scoped search that produces no candidate remains a recorded
search outcome, not fulfillment of the realization goal.

Every backend declares its required profiles, microscopic model class, actual
output TQFT, anomaly/chirality limitations, exact guarantees, numerical
obligations, and refusal predicates. In particular, a construction producing
$Z(\mathcal C)$ may not claim that its bulk output is the input
$\mathcal C$.

The module outputs a declarative `HamiltonianSpec` with lattice and geometry,
local Hilbert spaces or graded degrees of freedom, local operators, interaction
supports, coefficients and parameter domains, boundary conditions, constraints,
and symmetries. The canonical specification, not generated backend code, is the
scientific definition of the model.

### 5.7 Hamiltonian implementation checker and compiler

**Responsibility:** determine whether concrete computations faithfully realize
the `HamiltonianSpec`.

Checks may include type and dimension consistency, Hermiticity, locality, site
and bond enumeration, boundary terms, fermionic sign conventions, gauge
constraints, exact symmetries, small-system matrix elements, and cross-backend
small-system spectra or matrices.

The result is an `ImplementationConformanceReport`, followed by separate scoped
`ScientificClaim`s for each implementation proposition. Report existence is
not itself acceptance, and it must not be confused with evidence that the
Hamiltonian realizes the target phase. A versioned admission policy states which
conformance claims are required before numerical evidence enters an
authoritative realization view.

If a requested operator or geometry primitive is unsupported, the compiler
returns an explicit unsupported result. New primitives enter through a reviewed,
generic extension with their own conformance fixtures.

### 5.8 Numerical simulation and observable extraction

**Responsibility:** execute immutable `NumericalRunSpec`s and extract declared
finite-size observables.

A `NumericalRunSpec` binds both the authoritative `HamiltonianSpec` and the exact
`CompiledHamiltonian` digest actually executed. It also records parameters,
geometry, boundary and topological sector, solver and control parameters,
precision and tolerances, initialization, seeds, convergence criteria,
environment identity, and applicable implementation-conformance claims.

A `RawNumericalRun` artifact preserves raw outputs and convergence traces. An
`ObservableEstimate` records the extractor version, finite numerical controls,
uncertainties, and dependencies. Randomness and degenerate-subspace conventions
must be explicit. For nearly degenerate ground states, subspaces and projectors
are often more canonical than individual eigenvectors.

### 5.9 Numerical analysis and evidence assessment

**Responsibility:** evaluate numerical compatibility between a model and target
TQFT without claiming an assumption-free proof.

An `AnalysisSpec` explicitly records preprocessing, data selection, scaling
models, fitting windows, correction terms, uncertainty model, label and basis
alignment, target predictions, competing hypotheses, and decision rules. A
fixed engine executes it to produce an `AnalysisResult`.

The same raw data must support multiple reasonable analysis specifications. An
`EvidenceAssessment` stores the four canonical numerical axes and compares these
branches. A named aggregation policy may summarize:

- support stable across tested analyses;
- numerical incompatibility within a declared domain;
- analysis sensitivity;
- conflicting observables or methods;
- insufficient data;
- indistinguishable competing hypotheses; or
- unsupported/out-of-distribution use.

Target fingerprints can include ground-state sectors, gaps and splittings,
topological entanglement quantities, quantum dimensions, modular data,
topological spins, central charge, quantized responses, spin/parity sectors,
fusion or braiding observables, and boundary behavior. Required observables are
chosen to distinguish the target from explicit competitors; no fixed small set
is sufficient for every pair of TQFTs.

If target, hypothesis-set, proposal, parameter, observable, geometry, stopping,
analysis, or evidence/aggregation-policy selection used numerical feedback, the
complete adaptive history, optimization objective, exposures, attempt count,
selection/stopping rule, and held-out data are mandatory artifacts. The evidence
policy distinguishes post-selection exploratory from confirmatory claims; a
frozen final snapshot alone is not preregistration.

### 5.10 Human and agent curation

**Responsibility:** allow scientific judgment without erasing provenance or
crossing trust boundaries.

Allowed typed operations include candidate submission, annotation, literature
assertion, human proof or refutation, review, dispute, proposed equivalence,
benchmark nomination, quarantine, retraction request, and priority assignment.
Each operation becomes an auditable event.

Human verification-degree labels are not edits to machine outcomes. They are
new scoped claims or reviews. A versioned aggregation policy derives the
human-readable status only after applying lifecycle, evidence-validity,
current-policy-coverage, review, and conflict rules; “nonretracted” alone is
insufficient.

## 6. Knowledge-base model

### 6.1 Storage roles

The logical knowledge base has three layers:

1. **Immutable artifact registry:** exact tensors, presentations, certificates,
   Hamiltonian specifications, raw runs, analyses, reports, and manifests,
   addressed by content identity.
2. **Append-only record and event ledger:** `ScientificClaim` and
   `ExecutionRunRecord` objects, provenance, reviews, disputes, supersession,
   retraction, and collection changes.
3. **Versioned derived views and indexes:** current strict catalog, curated
   catalog, refuted frontier, open problems, query indexes, and human-readable
   pages.

This separation is logical; it does not prescribe physical storage products.

### 6.2 Entity and identity model

At minimum, the system distinguishes:

- `entity_id`: a durable identity for a proposed mathematical or physical
  object;
- `entity_version_id`: one version of its metadata;
- `presentation_id`: a particular labeled, based, gauge-dependent or
  construction-specific representation;
- `artifact_hash`: immutable content identity;
- `claim_id`: one scientific proposition and outcome;
- `run_id`: one canonical `ExecutionRunRecord` for a search, verification,
  compilation, simulation, extraction, or analysis execution;
- `collection_snapshot_id`: immutable collection membership; and
- `policy/profile_id`: the versioned semantics used to derive a verdict.

Candidate deduplication by content and theory equivalence are deliberately
different operations.

### 6.3 Claim model

Every consequential claim conforms exactly to the canonical immutable envelope
in [CORE_MODEL.md](CORE_MODEL.md); this architecture does not define a shadow
schema. Reviews, disputes, evidence-validity assessments,
current-policy-coverage evaluations, supersession, and retraction are separate
append-only records linked to the claim. Query projections MAY join those
records, but MUST NOT serialize them back into mutable claim fields.

Exact outcomes include proof, disproof, and completed-method unresolved results;
numerical outcomes use the four canonical evidence axes. Operational states such
as unsupported, incomplete input, resource exhaustion, and software error are
not scientific refutations and do not emit an exact outcome.

### 6.4 Verification profiles as a dependency graph

An acceptance profile declares prerequisites, required artifact fields, atomic
predicates, acceptance logic, certificate forms, and a version. The normative
initial prerequisite graph is maintained only in
[CORE_MODEL.md](CORE_MODEL.md). The architecture supports a versioned DAG with
multiple parents, so sphericality, unitarity, braiding, ribbon structure,
nondegeneracy, and the transparent sector remain separately registered
predicates rather than a scalar level.

Center construction is represented separately as a certified relation from a
fusion category to a candidate presentation of its center, which must then pass
its applicable braided/modular checks. Spin profiles require separately
registered spin and invertible data. This sketch is not a claim that all theory
classes fit a single hierarchy. Multiple profiles may apply to one
presentation. The database derives summary badges from atomic claims and a named
aggregation policy; users can always inspect the full verification matrix.

### 6.5 Labels

Labels are separated into namespaces:

- **computed structural labels:** rank, multiplicities, theory class,
  semisimplicity, unitarity, transparent sector, and other derived properties;
- **epistemic labels:** exact proof, exact refutation, numerical support,
  unresolved, evidence under review or invalidated, current-policy coverage,
  or conflict;
- **provenance labels:** exact checker, formal proof, numerical inference,
  literature assertion, human curation, or LLM proposal;
- **collection/workflow labels:** fixture, regression case, benchmark candidate,
  search candidate, quarantine, or recheck priority; and
- **free annotations:** useful for discovery but non-authoritative unless a
  future versioned policy explicitly consumes them.

Manual editing is allowed for curated and workflow labels through audited
events. Computed labels are regenerated from their dependencies.

### 6.6 First-class relations

Relations between theories, presentations, constructions, and models are
first-class claims, not unproven metadata fields. Relations carry evidence,
scope, provenance, and status. A theory may have many presentations and many
lattice models; a parameterized model may support claims about different phases
in different regions.

### 6.7 Dependency, invalidation, and revalidation

All derived records declare dependencies. If a presentation is corrected, a
supporting claim is retracted, or a relevant checker bug is found, the system
identifies affected descendants and marks their evidence invalid or under
review. If a profile, aggregation policy, catalog, or hypothesis snapshot
changes, an old scoped claim remains interpretable under its original scope but
may be marked `NOT_EVALUATED_UNDER_CURRENT_POLICY`. Human disputes create review
or conflict records rather than mutating the claim. Historical outcomes are
never deleted.

Revalidation creates a new run and new claims. Current views choose among them
using explicit evidence-validity, review, current-policy-coverage, and
aggregation policies.

### 6.8 Dynamic collection governance

Collections and views have distinct purposes:

- conformance fixtures define supported semantics;
- regression suites preserve discovered failures;
- evaluation benchmarks measure capability;
- the proposal archive contains every submitted object, regardless of outcome;
- operational work queues select unresolved or otherwise actionable records;
- profile-qualified and refuted catalog views select claims under a policy;
- numerical evidence corpora support method development; and
- realization libraries connect models and theories.

Every published collection or catalog-view snapshot is an immutable manifest.
Policy-permitted exclusion from a test or benchmark collection uses an audited
event and a successor snapshot. The proposal archive is inclusion-only. A
catalog view changes when any declared input changes—new claims, lifecycle,
evidence-validity, review/dispute/conflict or policy-coverage records, or a
versioned view policy—and is then re-derived. Claims themselves are not mutated.
Deprecation, retraction, and tombstones preserve history. A score is identified
by system version, benchmark snapshot, and evaluation policy.

### 6.9 Coverage claims

The database may call a search complete only relative to declared bounds and a
versioned search/profile definition, for example a maximum rank, fusion
multiplicity, theory class, and allowed construction space. The enumeration log
or other coverage certificate is stored as evidence.

## 7. Principal workflows

### 7.1 Exact positive path

1. A proposer submits a `CategoricalPresentation` and provenance.
2. Schema and exact-domain validation canonicalize or reject the input.
3. Witness synthesis optionally produces exact missing structure data.
4. A deterministic assembly step creates a new immutable completed
   `CategoricalPresentation`; the partial input and witness remain separate.
5. The exact checker independently runs the selected atomic predicates on the
   completed presentation.
6. Proof certificates and atomic claims enter the ledger.
7. A profile assessment is derived; unsupported predicates remain explicit.
8. Exact `TopologicalData` are derived and receive their own structured-value
   claims.
9. A request/manifest and coverage claim expose required, optional, missing,
   and unsupported topological data.
10. Identity, equivalence, and novelty claims are evaluated separately.
11. A registered construction may produce a dimension- and
   tangential-structure-bearing `TQFTPresentation`; the category itself is not
   relabeled as the TQFT.
12. `TypedTQFTConstructionProfile@v1` evaluates deterministic TQFT admission.
13. Versioned catalog views expose each layer separately.

### 7.2 Exact negative path

1. A supplied presentation fails an exact equation, or a global obstruction is
   proposed against a fully scoped `CompletionProblemSpec`.
2. The checker emits an exact counterexample or validates a negative
   certificate.
3. The claim records the exact negated proposition and quantifier scope.
4. Search systems may consume the negative result as a no-good constraint only
   at the proven scope.
5. The candidate remains queryable in refuted and historical views.

### 7.3 Lattice evidence path

1. A profile-qualified `TQFTPresentation`, `RealizationTargetSpec`, and exact
   discriminating data are selected.
2. Applicable backend contracts produce one or more `HamiltonianProposal`s and
   declarative `HamiltonianSpec`s, with the actual output TQFT stated.
3. Compilation, implementation-conformance claims, and independent small-system
   cross-checks run.
4. Each `NumericalRunSpec` binds the exact `CompiledHamiltonian` digest and
   generates an immutable `RawNumericalRun`.
5. Deterministic extractors produce finite-control observable estimates.
6. Multiple declared analyses compare target and competing hypotheses while
   preserving any adaptive search/selection history.
7. Evidence assessment records the four numerical axes and named aggregate
   summaries.
8. Separate scoped `ScientificClaim`s state finite-observable compatibility,
   gap evidence, intrinsic-order evidence, TQFT discrimination, stable-region
   evidence, or counterevidence without strengthening one into another.

### 7.4 Knowledge revision path

1. A new artifact, bug report, human proof/refutation, or policy revision is
   submitted as a typed event.
2. The system records review and provenance.
3. Dependencies and affected historical claims are identified.
4. New runs and claims supersede but do not erase old ones.
5. New collection snapshots and current views are materialized.

## 8. Failure and abstention semantics

The architecture requires the canonical orthogonal axes in
[CORE_MODEL.md](CORE_MODEL.md). Illustrative values below deliberately remain in
their own namespaces:

- run status: `NOT_RUN`, `INPUT_INCOMPLETE`, `UNSUPPORTED`, or
  `EXECUTION_ERROR`;
- exact scientific outcome: `UNRESOLVED` or `DISPROVED`;
- numerical discrimination/robustness: `TARGET_NOT_COMPATIBLE` or
  `ANALYSIS_SENSITIVE`;
- evidence validity: `UNDER_REVIEW` or `INVALIDATED`;
- current-policy coverage: `NOT_EVALUATED_UNDER_CURRENT_POLICY`;
- applicability: `INAPPLICABLE`; and
- agreement: `CONFLICTING_CLAIMS`.

`INCONCLUSIVE` and `TARGET_DISFAVORED_WITHIN_SCOPE` MAY appear only as summaries
derived by a named numerical aggregation policy. None of these values may be
collapsed into a generic failure flag or silently mapped to another axis.

## 9. Queries that the architecture must support

Schema and indexes should be tested against scientific questions such as:

- Which rank-bounded fusion rings have an exact categorification proof,
  a global obstruction, or remain open?
- Which presentations pass pentagon and rigidity but lack any checked braiding?
- Which fusion categories admit multiple inequivalent profile-qualified
  braidings?
- Which theories satisfy a declared exact profile under its selected policy but
  have no lattice proposal?
- Which lattice realization claims are robust across analysis families, and
  which have contradictory observables?
- Which records depend on a checker release later found to contain a bug?
- Which theories are related by center, gauging, condensation, mirror, Morita,
  or Witt claims, and what evidence supports each edge?
- Which entries were manually added to or removed from a particular benchmark
  snapshot, and why?
- Which novelty claims were made against an obsolete catalog snapshot?
- What did the strict catalog contain as of a given historical snapshot?

Human-readable dossiers should answer the same questions without hiding the
underlying claims and artifacts.

## 10. Architectural invariants

The following invariants are mandatory:

1. no published scientific claim without provenance and a precise proposition;
2. no exact verification based on floating-point tolerance;
3. no numerical realization evidence represented as an exact TQFT proof;
4. no automatic merging of mathematical entities from incomplete invariants;
5. no mutation of immutable artifacts or collection snapshots;
6. no in-place human overwrite of machine claims;
7. no negative existence claim inferred merely from search failure;
8. no derived record without declared dependencies;
9. no silent fallback, omitted predicate, or changed evidence threshold;
10. no current status that cannot be rebuilt from the ledger and named policy;
11. no trusted candidate-specific generated code without formal promotion; and
12. no unscoped claims of novelty, completeness, or realization.

## 11. Initial implementation slice and extensibility

The first vertical slice should be deliberately small: a versioned corpus of
known positive, negative, incomplete, gauge-transformed, relabeled, and
nonunitary/degenerate examples; exact checking for initial based-ring and
the complete v1 fusion-category predicate contract; profile-appropriate typed
exact-data derivation; database ingestion; human-readable verification matrices;
and replay. Braided and unitary-modular categorical profiles, followed by typed
TQFT construction claims, are planned expansions rather than implicit
assumptions of the initial checker.

The ontology must already distinguish categorical and TQFT presentations so
that slightly degenerate, unitary super-modular, spin, nonsemisimple, and
higher-dimensional extensions can be added without redefining prior claims.
Initial support can be narrow; unknown structures remain explicit and
unsupported rather than being forced into a bosonic schema.

Only after the exact artifact and database loop is stable should search breadth
and lattice numerical workflows scale. The future material layer consumes
versioned theory, enrichment, lattice, and evidence artifacts through new
profiles and relations; it does not require rewriting the TQFT core.
