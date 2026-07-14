# Knowledge Base and Scientific Data Governance

Status: design policy  
Scope: all scientific records produced, imported, reviewed, or used by autoTQFT

## 1. Purpose

The autoTQFT knowledge base is the durable scientific memory of the project. It must
support an evolving body of exact mathematical results, numerical evidence, proposed
models, refutations, benchmark snapshots, and human scientific judgment without
silently rewriting history.

The knowledge base is not merely a collection of current JSON files, and it is not a
single mutable table of theories. Its logical model has three layers:

1. **Immutable artifacts** contain the actual scientific inputs and outputs.
2. **An append-only claim and event ledger** records what was asserted, checked,
   reviewed, superseded, or refuted, by whom or by which engine, and under which
   specification.
3. **Materialized views** provide convenient current catalogs, benchmark sets, and
   human-readable summaries. Views are derived and rebuildable; they are never the
   primary scientific record.

This document specifies the required semantics and governance. It deliberately does
not choose a database product, object store, graph engine, or query implementation.

## 2. Governing principles

### 2.1 Artifacts are immutable; knowledge is revisable

Once registered, an artifact's bytes and scientific meaning MUST NOT be modified in
place. Corrections create a new artifact and an event relating it to the old one.
Knowledge may change through new claims, refutations, retractions, or supersession,
while the historical record remains reproducible.

### 2.2 Claims are scoped, not timeless booleans

`verified`, `novel`, `equivalent`, and `realizes` are not free-standing flags. Every
claim MUST state its scope, evidence, dependencies, and governing specification. For
example:

> Certificate C passes acceptance profile P using verifier release V.

is meaningful, whereas an unqualified `verified: true` is not.

### 2.3 Exact results and empirical evidence use different semantics

An exact categorical predicate or typed-TQFT construction claim is supported by
replayable exact evidence. A lattice-realization claim is normally an assessment
of finite numerical evidence and may be inconclusive or analysis-sensitive. The
knowledge model MUST NOT collapse these into a common confidence score or a
common `verified` state.

### 2.4 Presentation is not mathematical identity

Object ordering, gauge, fusion-space basis, number-field presentation, Hamiltonian
syntax, and lattice labeling may change without changing the underlying scientific
object. Conversely, matching fusion rules or modular data does not in general prove
that two TQFTs are equivalent. The system MUST preserve this distinction.

### 2.5 Every derived claim is traceable and replayable

Formal and numerical conclusions MUST be traceable to immutable inputs, an engine
release, a versioned profile or analysis specification, and an execution record. Human
or LLM-generated prose may explain a claim but is not its evidence.

### 2.6 Ambiguity and absence are first-class outcomes

`UNRESOLVED`, `UNSUPPORTED`, `ANALYSIS_SENSITIVE`,
`CONFLICTING_ANALYSES`, and `CONFLICTING_CLAIMS` are legitimate values on their
respective axes; `INCONCLUSIVE` is a legitimate derived numerical summary.
Failure to find a witness is not a refutation, and failure to find a lattice
realization is not evidence that none exists.

## 3. Core logical objects

### 3.1 Artifact

An artifact is an immutable, schema-identified payload. Its record MUST include:

- a cryptographic content digest over canonical bytes;
- an artifact type and schema version;
- creation or import time;
- producer identity and producer type: human, deterministic engine, stochastic engine,
  LLM-assisted tool, or external source;
- parent input digests and derivation metadata, when derived;
- software release, environment, and execution identifier, when computed;
- validation status for syntax and schema only;
- licensing or redistribution constraints for imported material;
- optional signatures or attestations.

Artifacts include, but are not limited to:

- fusion-rule candidates and categorical presentations;
- exact number-field definitions and embeddings;
- $F$-, $R$-, pivotal, ribbon, spin, and related structure data;
- exact verification certificates and equation-residue reports;
- topological-data bundles;
- equivalence or obstruction certificates;
- Hamiltonian specifications and compiled backend representations;
- raw numerical runs, solver logs, and convergence traces;
- observable estimates, analysis specifications, and analysis results;
- realization-evidence assessments;
- dataset manifests;
- imported literature records and curated annotations.

The content digest identifies the artifact presentation, not necessarily the abstract
scientific object represented by it.

### 3.2 Scientific entity

A scientific entity is a stable referent used to gather presentations and claims. It
MAY represent:

- a fusion ring;
- a fusion category;
- a braided or ribbon category;
- a modular or slightly degenerate/super-modular categorical object;
- a typed TQFT with explicit dimension, tangential structure, and anomaly data;
- a center or state-sum construction;
- a topological phase or physical enrichment;
- a lattice Hamiltonian family or a specific parameter point;
- a numerical experiment;
- a material candidate in a future extension.

Entity identifiers are administrative handles, not proofs of identity. Creating one
entity rather than two MUST NOT be used as evidence that two presentations are
mathematically equivalent.

### 3.3 Presentation

A presentation links an immutable artifact to an entity and declares how the artifact
represents it. Presentation metadata MUST make conventions explicit, including where
relevant:

- ordering and names of simple objects;
- fusion-space bases and gauge convention;
- duality and orientation conventions;
- exact number field, chosen complex embedding, and conjugation;
- normalization of $F$, $R$, $S$, and $T$;
- framing, tangential structure, and transparent local sector;
- lattice indexing, fermionic operator ordering, and boundary conventions.

`TheoryPresentation` is an abstract envelope. Concrete
`CategoricalPresentation` and `TQFTPresentation` kinds are not interchangeable;
a registered exact construction claim connects them. Lattice evidence binds a
`TQFTPresentation` through `RealizationTargetSpec`. The type contracts are in
[THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md).

The system SHOULD support certified transformations between presentations, such as
object relabeling, gauge changes, mirror/reverse, or exact Hamiltonian rewrites.

### 3.4 Claim

A claim is a structured assertion and MUST conform exactly to the canonical
immutable envelope in [CORE_MODEL.md](CORE_MODEL.md). This document does not
define another field list. Contrary evidence is another claim or assessment;
lifecycle, review, dispute, evidence-validity, and current-policy-coverage
records are append-only records linked to the claim rather than fields edited
inside it.

`claim_class_id_and_version` identifies the registered semantic proposition
family and outcome scheme. `epistemic_class_id_and_version` identifies how the
assertion was produced. The only canonical registries are in
[CORE_MODEL.md](CORE_MODEL.md); governance and views index both axes
independently. For example, a pentagon predicate and a human-supplied pentagon
proof share `PREDICATE_EVALUATION` but have different epistemic classes, while
exact modular data use
`STRUCTURED_VALUE_ASSERTION` plus `RELEASED_EXACT_ENGINE`. Neither record can be
edited into curated or numerical evidence; a new claim may cite it instead.

### 3.5 Event

The event ledger is append-only. Events record state transitions and governance acts,
including:

- artifact registration or quarantine;
- claim assertion, review, confirmation, challenge, supersession, retraction, or
  refutation;
- entity split or proposed merge;
- presentation attachment or detachment;
- dataset-snapshot publication or withdrawal;
- engine, schema, acceptance-profile, or analysis-policy release;
- bug discovery and impact assessment;
- revalidation request, completion, or failure;
- human curation decisions;
- import, export, or provenance correction.

An event MUST identify its actor, reason, affected records, and evidence. Existing
events are never rewritten; an erroneous event is corrected by a later event.

## 4. Identity, equivalence, and novelty

### 4.1 Three identities must remain distinct

The system MUST distinguish:

1. **Byte identity**: identical artifact digests.
2. **Presentation equivalence**: a certified relabeling, gauge transformation, field
   isomorphism, or other representation change.
3. **Scientific equivalence**: the appropriate mathematical or physical equivalence
   for the declared theory class, supported by an explicit certificate or curated
   evidence.

No canonicalization algorithm may silently upgrade one level to another. Incomplete
canonicalization is expected and MUST result in possible-duplicate links rather than
forced merging.

### 4.2 Typed equivalence relations

`equivalent_to` is too vague on its own. Relations SHOULD be typed, for example:

- isomorphic fusion rings;
- monoidally equivalent fusion categories;
- braided/ribbon equivalent categories;
- presentation-gauge equivalent;
- Morita equivalent;
- Witt equivalent;
- related by mirror/reversal;
- differs by an invertible phase;
- shares modular data;
- physically realizes the same infrared phase under a declared notion.

Relations may be symmetric, directed, transitive, or conjectural according to their
type. The query layer MUST NOT infer stronger equivalences from weaker ones. In
particular, identical fusion rules or identical $(S,T)$ data do not establish braided
equivalence.

### 4.3 Entity merge and split policy

Entities MUST NOT be destructively merged. A proposed merge creates a reviewed
equivalence claim and a materialized alias view. If later evidence distinguishes the
objects, a split event can restore separate views without losing history.

### 4.4 Novelty is snapshot-relative

A novelty claim MUST name:

- the exact catalog and literature snapshots searched;
- the equivalence notion used;
- the search methods and known coverage limits;
- the time of assessment;
- whether the result means new presentation, fusion ring, categorification, braiding,
  UMTC/spin TQFT, Witt class, or physical realization.

`not found in snapshot X` MUST NOT be rendered as the unconditional claim `new`.

## 5. Scientific entity and relation vocabulary

The vocabulary is extensible and versioned. Its initial relation types SHOULD include:

- `has_presentation`;
- `categorifies` and `has_fusion_ring`;
- `admits_braiding` and `has_braided_structure`;
- `center_of` and `state_sum_from`;
- `mirror_of`, `stacking_of`, and `condenses_to`;
- `has_exact_certificate` and `fails_profile`;
- `has_topological_data`;
- `implemented_by_hamiltonian_spec`;
- `compiled_to_backend_artifact`;
- `has_numerical_run` and `analyzed_by`;
- `evidence_for`, `evidence_against`, and `does_not_distinguish`;
- registered finite-observable, gap, intrinsic-order, target-discrimination,
  stable-region, or numerical-counterevidence propositions;
- `derived_from`, `depends_on`, and `supersedes`;
- `included_in_snapshot` and `excluded_from_snapshot`;
- `identified_with_literature_object`;
- `has_physical_enrichment`.

Every relation type MUST declare its domain, range, symmetry/transitivity properties,
permitted evidence classes, and invalidation behavior.

## 6. Exact labels, numerical assessments, and curated labels

### 6.1 Exact outcomes and derived profile labels

A released exact checker emits an `ExecutionRunRecord`, certificate evidence,
and scoped atomic claims with scientific outcome `PROVED`, `DISPROVED`, or, for
a completed registered method, `UNRESOLVED`. Applicability is evaluated for the
predicate and subject; evidence validity and current-policy coverage are linked
records; agreement is derived over a proposition-equivalence set. A single
checker does not emit those view axes. Human-readable profile labels are derived
from the resulting records by a versioned aggregation policy. Examples include:

```text
FUSION_RING_PROFILE_PROVED
FUSION_CATEGORY_PROFILE_PROVED
UNITARY_SPHERICAL_PROFILE_PROVED
BRAIDED_CATEGORY_PROFILE_PROVED
UMTC_PROFILE_PROVED
SLIGHTLY_DEGENERATE_RIBBON_PROFILE_PROVED
UNITARY_SUPERMODULAR_PROFILE_PROVED
EXACT_OBSTRUCTION_PROVED
```

The derived label MUST bind to the artifact digest, checker release, profile
version, aggregation-policy version, and full result artifacts. `DISPROVED`
requires a replayable failed equation or checked obstruction with explicit
quantifier scope. Timeout or resource exhaustion yields run status
`RESOURCE_LIMIT` and no new exact outcome; `UNSUPPORTED` is likewise a run
status, not a negative mathematical label.

### 6.2 Numerical assessments

Numerical records MUST preserve the separation

```text
raw run -> observable estimate -> analysis result -> evidence assessment.
```

Assessments store exactly the four axes registered in `CORE_MODEL.md`:

```text
direction
discrimination
robustness
data_adequacy
```

Named summaries such as `TARGET_SUPPORTED_WITHIN_SCOPE`,
`TARGET_COMPATIBLE_NOT_IDENTIFIED`, `TARGET_DISFAVORED_WITHIN_SCOPE`,
`CONFLICTING_EVIDENCE`, or `INCONCLUSIVE` are derived only by a versioned
aggregation policy. Each is conditional on a dataset, numerical controls,
analysis family, hypothesis set, and `RealizationTargetSpec`; none is an exact
realization proof.

### 6.3 Curated labels

Names, aliases, literature matches, relevance tags, benchmark difficulty, and novelty
assessments are curated labels. They MUST include provenance and policy version. They
MAY be disputed without altering exact machine claims.

Human-readable views MUST visually distinguish exact, numerical, and curated labels.

## 7. Provenance and actor policy

Every artifact, claim, and event MUST identify its provenance. Actor records SHOULD
distinguish:

- deterministic released software;
- stochastic released software;
- human contributor or reviewer;
- LLM or agent and its model/tool configuration;
- external database, paper, or repository.

LLM involvement is provenance, not evidence. LLM-authored code may become part of a
released engine only through the same review, test, and release process as any other
code. Candidate-specific generated code MUST NOT issue authoritative exact labels.

Imported data MUST preserve the original citation, version, retrieval date, license,
and any transformation applied during import. A transcription into project format is
a new artifact linked to, not substituted for, the source.

## 8. Human edits and scientific curation

There are no in-place edits to scientific history. A human action MUST be represented
as one of:

- a new annotation or claim;
- a correction artifact;
- a supersession event;
- a retraction or refutation event;
- a dataset inclusion/exclusion event;
- an entity merge/split proposal.

The action MUST record the actor, rationale, evidence, and affected downstream records.
High-impact actions, including retracting a profile-qualified catalog entry, changing an
equivalence identification, or altering a benchmark's gold label, SHOULD require an
independent review event.

Administrative deletion is reserved for legal, privacy, or security requirements. A
tombstone MUST remain whenever permitted, explaining that an artifact existed and why
it is unavailable.

## 9. Versioning

The following versions are independent and MUST NOT be conflated:

- artifact schema version;
- scientific vocabulary version;
- acceptance-profile version;
- exact-engine release;
- Hamiltonian compiler/backend release;
- numerical analysis-policy version;
- individual dataset-snapshot version;
- report/view generator version.

A schema migration produces new presentation artifacts or a reversible migration
record; it does not mutate old artifacts. A change in a scientific definition or
acceptance condition requires a new profile version even if the data schema is
unchanged.

Old claims MUST remain replayable under their original versions. Current views MAY
prefer newer results, but MUST expose the historical result and the reason it was
superseded.

## 10. Dependency graph, revalidation, and invalidation

### 10.1 Explicit dependencies

Every derived artifact and claim MUST declare its direct dependencies. The resulting
dependency graph is used for impact analysis. Examples include:

- a UMTC claim depends on a specific $(F,R)$ presentation, number-field artifact,
  checker release, and profile;
- generated modular data depend on the profile-qualified categorical
  presentation and data
  engine release;
- a topological-data manifest depends on its request, each returned datum and
  structured-value claim, and explicit missing/applicability/run states;
- a compiled Hamiltonian depends on a Hamiltonian specification and compiler
  release;
- a numerical run specification and execution record bind the authoritative
  Hamiltonian specification, actual compiled digest, environment, and applicable
  implementation-conformance claims;
- an evidence assessment depends on raw runs, extractors, analysis specs, and target
  topological data;
- a novelty claim depends on an equivalence policy and catalog snapshot.

### 10.2 Revalidation triggers

Revalidation SHOULD be scheduled when:

- an engine bug is found;
- a dependency is retracted or corrected;
- a newer acceptance profile is published and a current-policy view requires
  evaluation under it;
- a schema migration changes semantics;
- an equivalence or identity claim changes;
- a numerical extractor or analysis policy changes;
- a benchmark gold record is corrected.

### 10.3 State model

Revalidation does not erase the old result. Claim lifecycle, evidence validity,
current-policy coverage, and revalidation-job status are separate axes. A
revalidation job may be:

```text
NOT_REQUESTED
QUEUED
RUNNING
COMPLETED
FAILED
CANCELLED
```

The old claim remains valid under its recorded proposition, evidence, and
policy unless that evidence is specifically invalidated or the claim is
retracted. A newer policy may instead leave it
`NOT_EVALUATED_UNDER_CURRENT_POLICY`. A successful rerun creates a new claim. A
failed revalidation job records `EXECUTION_ERROR`, `RESOURCE_LIMIT`, or another
run status; it creates a contradiction or refutation only when it produces the
corresponding scientific evidence.

Invalidation propagation MUST be relation-aware. For example, correcting a display
alias does not invalidate an exact certificate, while correcting an $F$-symbol
presentation may invalidate every downstream topological datum and lattice
construction that depends on it.

## 11. Dynamic datasets and snapshots

Test suites, benchmarks, proposal archives, catalog snapshots, and realization
libraries are expected to evolve. Each published dataset or view snapshot is an
immutable manifest containing:

- included artifact/entity identifiers and exact versions;
- roles or partitions, such as train, development, validation, or hidden holdout;
- inclusion and exclusion criteria;
- gold-label provenance and evidence grade;
- parent snapshot, change summary, and reviewers;
- applicable schema, profile, and evaluation-policy versions;
- a manifest digest.

For collections whose policy permits those operations, adding, excluding,
relabeling, or repartitioning one item creates a new snapshot. Proposal-archive
membership is permanent, while catalog snapshots are re-derived from claims and
policy rather than edited. Historical scores and claims remain bound to their
original snapshot.

The project MUST distinguish at least:

1. **Conformance suites** for correctness of generic checkers and compilers.
2. **Regression suites** containing minimal reproductions of discovered bugs.
3. **Evaluation benchmarks** for search quality, coverage, calibration, and abstention.
4. **Proposal archives** containing all submitted proposals and their outcomes.
5. **Operational work queues** selecting actionable records as rebuildable views.
6. **Profile-qualified catalog snapshots** containing claims selected under a
   named exact profile and aggregation policy.
7. **Numerical evidence corpora** containing raw and analyzed lattice results.

Benchmark governance MUST record exposure and leakage. A discovery produced after
repeated tuning on a visible benchmark cannot be counted as an independent benchmark
discovery. It may enter the next regression or benchmark version with that provenance.

Where collection policy permits exclusion, it MUST use an event with a reason,
not silent deletion. An incorrect fixture remains discoverable as deprecated or
retracted so historical results can be interpreted. A registered proposal is
never removed from the proposal archive; availability or legal deletion is
represented by a tombstone when required.

## 12. Refutations, contradictions, and the open frontier

Negative knowledge is scientifically valuable and MUST be queryable.

### 12.1 Exact refutation semantics

A refutation MUST state exactly what is ruled out and under which assumptions. Examples
include:

- a fusion rule violates associativity;
- a supplied $F$-presentation fails a named pentagon equation;
- no solution exists to a bounded polynomial system, supported by a checked
  obstruction certificate.

Refuting one presentation does not refute all categorifications of its fusion ring.
Failure of one lattice ansatz does not refute realizability of the TQFT.

### 12.2 Numerical counterevidence

A numerical dataset may disfavor a target or be incompatible with it under a
named finite dataset, analysis specification, and hypothesis-set snapshot. That
is a `NUMERICAL_EVIDENCE_ASSESSMENT` outcome, not exact `DISPROVED`. It does not
refute a thermodynamic-limit realization proposition, a Hamiltonian family, or
all lattice realizations unless a separate exact theorem establishes that
implication.

### 12.3 Contradictions

Conflicting claims MUST coexist until resolved. The system SHOULD expose contradiction
sets containing the competing claims, evidence, scopes, and review status. A current
view may state which claim is preferred under a policy, but may not hide the conflict.

### 12.4 Open-frontier records

The knowledge base SHOULD represent open scientific tasks, such as:

- a fusion ring with unresolved categorifiability;
- a fusion category with unknown braidings;
- a profile-qualified TQFT presentation with no known lattice proposal;
- a lattice proposal with analysis-sensitive evidence;
- possible duplicate theories lacking an equivalence certificate;
- missing discriminating observables;
- a novelty claim awaiting literature review.

An open-frontier record SHOULD link the current evidence, blockers, attempted methods,
and machine-readable next-task suggestions. This supports search without converting
absence of success into a negative claim.

## 13. Materialized views

Materialized views are cached answers derived from the ledger and artifacts. Examples
include:

- the current profile-qualified TQFT catalog under a chosen acceptance profile;
- all known presentations of one entity;
- all lattice proposals and evidence grades for a target TQFT;
- unresolved candidates or active contradictions;
- a named benchmark snapshot;
- records affected by a verifier bug;
- the current open frontier;
- a human-readable theory page.

Every view MUST expose:

- the query or view definition and its version;
- the ledger cutoff or snapshot identifier;
- relevant policy/profile versions;
- a generation time and digest;
- enough information to rebuild it.

Views MAY select a preferred name or presentation, but MUST retain links to alternatives
and the policy that selected the preference. Deleting a view never deletes its source
records.

## 14. Query and API requirements

The logical API MUST support:

- lookup by artifact digest, entity, claim, event, or dataset snapshot;
- exact retrieval of historical state at a ledger cutoff;
- traversal of provenance and dependency graphs in both directions;
- retrieval of all evidence for and against a claim;
- typed equivalence and construction queries;
- discovery of evidence-invalidated, under-review, or policy-impacted
  downstream claims;
- exact-value queries without conversion to floating point;
- filtering by theory class, tangential structure, unitarity, semisimplicity, rank,
  fusion multiplicity, and acceptance profile;
- retrieval of required, optional, available, missing, unsupported, and
  inapplicable topological data for a named request/target;
- queries over unresolved, refuted, retracted, or contradictory records;
- export of a complete replay bundle for any formal or numerical claim;
- stable pagination and machine-readable error semantics;
- explicit `unknown`, `unsupported`, and `not assessed` responses rather than missing
  fields being interpreted as false.

The API MUST distinguish canonical artifact bytes from rendered convenience formats.
Queries that depend on a mutable `latest` view SHOULD return the resolved snapshot and
policy versions with the response.

## 15. Human-readable requirements

Every scientific entity page or generated report SHOULD make the following visible
without requiring source-code inspection:

- what object is being discussed and under which theory profile;
- the preferred presentation and available alternatives;
- exact, numerical, and curated claims shown as different classes;
- claim lifecycle, exact or numerical outcome, evidence validity,
  current-policy coverage, and disagreement shown as separate axes;
- supporting evidence and separately asserted contrary claims or assessments;
- acceptance profile, engine, dataset snapshot, and analysis versions;
- complete provenance and direct artifact links;
- known equivalences and the strength of their evidence;
- topological-data request coverage, including required missing or unsupported
  items;
- open questions and failed attempts;
- whether LLM assistance occurred anywhere in proposal or curation;
- concise mathematical values rendered from exact data, with exact source available.

Human-readable names and summaries are conveniences. Copying or editing them MUST NOT
alter the underlying entity, claim, or artifact.

## 16. Future material-realization extension

The current project does not propose actual materials, but the knowledge model MUST
allow that layer to be added without changing the identity of TQFT or lattice records.
Future entity types may include:

- physical enrichment and symmetry-fractionalization data;
- required local degrees of freedom, filling, and microscopic symmetries;
- material candidates, structures, compositions, and preparation conditions;
- ab initio and effective-model artifacts;
- experimental signatures and measurements;
- material-realization claims and counter-evidence.

The extension should connect through typed relations such as:

```text
TQFT --has_physical_enrichment--> EnrichedPhase
EnrichedPhase --implemented_by--> LatticeModelFamily
LatticeModelFamily --compatible_with--> MaterialCandidate
MaterialCandidate --supported_by--> ExperimentalOrAbInitioEvidence
```

Material compatibility and experimental realization are separate empirical claim
classes. They MUST NOT retroactively change exact categorical or typed-TQFT
construction claims. Material
identifiers and external database links require their own versioned provenance, since
external records and nomenclature may change.

## 17. Minimum governance checks

Before a record enters a published view, the system MUST be able to answer:

1. What immutable artifact or evidence supports it?
2. What exact claim is being made, and what is its epistemic class?
3. Which engine, profile, analysis, and dataset versions were used?
4. Can the result be replayed without trusting explanatory prose or an LLM judgment?
5. What upstream records does it depend on, and what would invalidate it?
6. What are its lifecycle, exact or numerical outcome, evidence validity,
   current-policy coverage, and disagreement states?
7. Was a human inclusion, exclusion, merge, or relabeling decision involved?
8. What reasonable alternative interpretations or possible duplicates remain?

If these questions cannot be answered, the record may remain exploratory but MUST NOT
enter an authoritative catalog or benchmark view.

## 18. Non-goals

This policy does not require:

- one universal canonical form for all TQFTs;
- automatic resolution of every equivalence or contradiction;
- a universal deterministic classifier for lattice numerical data;
- a fixed benchmark that never changes;
- a particular storage, graph, workflow, or reporting technology;
- deletion of old results whenever the project's current scientific view changes.

The goal is not to make scientific knowledge static. It is to make every change
explicit, attributable, reversible at the view level, and scientifically auditable.
