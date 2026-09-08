# Knowledge Base and Scientific Data Governance

**Audience:** scientific-data, API and storage contributors
**Status:** draft exploratory governance and reference design
**Purpose:** identify long-term record invariants for testing in real workloads

ADRs 0014, 0015, and 0028--0033 own the accepted storage, identity, normalized
claim, relation, migration, and external-source decisions. This document
retains the long-term invariants; it is not a current product implementation or
release plan. The debug `kb/` tree is not the live theory writer. Current
product state is owned by [Status](../STATUS.md) and the
[Roadmap](ROADMAP.md).

Scope: all scientific records produced, imported, reviewed, or used by autoTQFT

## 1. Purpose

The autoTQFT knowledge base is the durable scientific memory of the project. It must
support an evolving body of exact mathematical results, numerical evidence,
experimental predictions and measurements, proposed models, refutations,
benchmark snapshots, and human scientific judgment without silently rewriting
history. Experimental connections are part of the scientific objective;
Section 16 bounds their design and distinguishes realization paths.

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

> Exact predicate Q is proved under mathematical `VerificationProfile` P by
> method V with `MethodAssuranceProfile` M and replayable evidence E.

is meaningful, whereas an unqualified `verified: true` is not.

### 2.3 Exact results and empirical evidence use different semantics

An exact categorical predicate or typed-TQFT construction claim is supported by
replayable exact evidence. A lattice-realization claim is normally an assessment
of finite numerical evidence and may be inconclusive or analysis-sensitive. The
knowledge model MUST NOT collapse these into a common confidence score or a
common `verified` state.

Experimental measurements require their own preparation, calibration,
conditions, uncertainty, and interpretation evidence. They are distinct from
numerically simulated measurements, even when both address the same predicted
quantity. A shared knowledge view preserves these distinctions and dependencies.

### 2.4 Presentation is not mathematical identity

Object ordering, gauge, fusion-space basis, number-field presentation, Hamiltonian
syntax, and lattice labeling may change without changing the underlying scientific
object. Conversely, matching fusion rules or modular data does not in general prove
that two TQFTs are equivalent. The system MUST preserve this distinction.

### 2.5 Every derived claim is traceable and replayable

Run-produced formal and numerical conclusions MUST be traceable to immutable
inputs, an engine release, a versioned profile or analysis specification, and
an execution record. Human mathematical arguments and literature imports may
create separately typed reviewed/curated claims with their own evidence and no
fictional execution run; they enter a strict machine view only through a new
admitted replay run and machine claim. Human- or LLM-generated explanatory
prose is not evidence for a machine claim.

### 2.6 Ambiguity and absence are first-class states and results

`UNRESOLVED`, `UNSUPPORTED`, `ANALYSIS_SENSITIVE`,
`CONFLICTING_ANALYSES`, and `CONFLICTING_CLAIMS` are legitimate values on their
respective axes; `INCONCLUSIVE` is a legitimate derived numerical summary.
Failure to find a witness is not a refutation, and failure to find a lattice
realization is not evidence that none exists.

### 2.7 Durable state is not only a prompt, cache, or status narrative

Canonical scientific state lives in typed durable records and immutable
artifacts. Session context, LLM summaries, worker scratch, dashboard prose,
issue text, and process-local status may help resume or explain work, but they
cannot create, modify, or recover scientific authority on their own. Reusable
context and unprocessed remainder are retained rather than treated as
disposable merely because one session cannot consume them at once.

Raw evidence and purpose-specific projections are separate artifacts. A
projection MUST bind its source digest, method and version, selected fields and
an omission summary. A decision requiring full context must restore complete
coverage through retrieval, streaming or exhaustive chunking. Losing a
rebuildable projection is recoverable; losing the sole raw evidence for an
active claim is an integrity incident.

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
- evaluation identities, raw execution outputs, and declared projections;
- diagnostic hypotheses, repair proposals, and justified no-change assessments;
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
- a physical experiment, its prepared state, implemented operation, or system
  under study, with these subjects distinguished;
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
lifecycle, review, dispute, evidence-validity, evidence-availability, and
current-policy-coverage records are append-only records linked to the claim
rather than fields edited inside it.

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
- diagnostic support, retraction, repair verification, and justified no-change;
- evaluator exposure, acceptance, quarantine, and release-state changes;
- revalidation request, completion, or failure;
- human curation decisions;
- import, export, or provenance correction.

`DiagnosticHypothesis`, `RepairProposal`, and `NoChangeAssessment` are immutable
payload artifacts. Events may support, retract, execute, verify, or supersede
them, but an event is not a second mutable copy of their content.

An event MUST identify its actor, role, reason, affected records, and evidence.
High-impact event types declare authorization, independence, and review
requirements in their registry. Existing events are never rewritten; an
erroneous event is corrected by a later event.

## 4. Identity, equivalence, and external status

Catalogue entry granularity is owned by ADR 0016 (within equivalence@v1,
identity under `Aut(N) ⋉ Gauge` is decidable and exact); this section's caution
governs relations BEYOND the declared equivalence.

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

### 4.4 Three-database status is finite and literature is separate

`THREE_DATABASE_UNMATCHED` MUST name:

- the exact authenticated AnyonWiki, GHY, and finite-Kac snapshots;
- the category-reference role and comparison-profile manifests;
- the exact equivalence notion used;
- the terminal disposition evidence for every applicable plausible match; and
- the time of assessment.

Own-canon identity is a separate internal deduplication fact. Open literature
is essential agent knowledge but is not part of this finite denominator. A
paper match may be recorded as a curated characterization with provenance; a
literature search miss is never evidence. Neither `not found in snapshot X`
nor `THREE_DATABASE_UNMATCHED` may be rendered as the unconditional claim
`new to mathematics`.

## 5. Scientific entity and relation vocabulary

The vocabulary is extensible and versioned. Its initial relation types SHOULD include:

- `has_presentation`;
- `categorifies` and `has_fusion_ring`;
- `has_braided_structure(category_ref, braiding_presentation_ref)`;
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

An `admits_braiding` convenience edge, if exposed by a query API, is derived
only from an eligible exact claim whose unquantified candidate-braiding
predicate is bound by `quantifier_spec=EXISTS` over a declared
`CompletionProblemSpec`. It is not a second authoritative unary predicate and
cannot be inserted independently. The binary `has_braided_structure` relation
is a ground relation to one supplied, checked structure.

## 6. Exact labels, numerical assessments, and curated labels

### 6.1 Exact outcomes and derived profile labels

A released exact checker emits an `ExecutionRunRecord`, certificate evidence,
and scoped atomic claims with scientific outcome `PROVED`, `DISPROVED`, or, for
a completed registered method, `UNRESOLVED`. Applicability is evaluated for the
predicate and subject; evidence validity, evidence availability, and
current-policy coverage are linked records; agreement is derived over a
proposition-equivalence set. A single
checker does not emit those view axes. Human-readable profile labels are derived
from the resulting records by a versioned aggregation policy. The machine label
is parameterized by the canonical profile registry ID rather than inventing a
parallel enum:

```text
PROFILE_PROVED(profile_id, profile_version)
PROFILE_DISPROVED(profile_id, profile_version)
PROFILE_UNRESOLVED(profile_id, profile_version)
```

`PROFILE_UNRESOLVED` is derivable only when a completed registered method has
emitted an explicit exact `UNRESOLVED` profile-membership claim with the required
scope and evidence. A missing run, missing predicate, partial profile matrix,
inapplicable predicate, `UNSUPPORTED`, or `RESOURCE_LIMIT` is shown through the
requested-check, applicability, run, and coverage axes and cannot produce this
label.

For example, `profile_id` may be `BasedRingProfile`,
`FusionCategoryProfile`, `SphericalFusionCategoryProfile`,
`BraidedFusionCategoryProfile`, or `UnitaryModularTensorCategoryProfile` as
registered in [CORE_MODEL.md](CORE_MODEL.md). A product view may render friendly
phrasing, but it cannot create an unregistered combination profile such as a
unitary-spherical node merely for display. An exact obstruction remains a
separate proposition and claim, not a profile-label value.

The derived label MUST bind to the artifact digest, checker release, profile
version, aggregation-policy version, and full result artifacts. `DISPROVED`
requires a replayable failed equation or checked obstruction with explicit
subject/domain scope and logical quantifier. Timeout or resource exhaustion yields run status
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

Names, aliases, literature matches, relevance tags, benchmark difficulty, and
publication-novelty assessments are curated labels. They MUST include provenance and policy version. They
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

For a consequential LLM or multi-agent proposal process, provenance includes
the versioned task and orchestration policy, resolved input and retrieval
snapshots, model/release identifiers, every attempt and continuation, critiques
and disagreements, provider/task completion distinction, and the selection or
aggregation history. Keeping only a final winner creates invisible selection
bias. Scientifically useful calls are not omitted merely for token or monetary
cost; an actually unfinished task remains queryable as unfinished.

Model deprecation, provider drift, or inability to reproduce the same stochastic
proposal does not invalidate a downstream exact claim that has independent
replayable evidence. It may affect proposal-process studies or re-execution
coverage and is recorded there. Conversely, agreement among many models remains
proposal metadata and cannot substitute for evidence. Endpoint profiles,
credentials, local paths, and restricted prompt content obey the separate
privacy and information-classification policy rather than being exposed as
ordinary public provenance.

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

The action MUST record the actor, rationale, evidence, and affected downstream
records. High-impact actions route by CLASS (rewritten 2026-07-24, lead ruling —
the earlier single "risk-tier review policy" with independent-reviewer/quorum
requirements conflated three unlike classes and contradicted the constitution's
two-gate design):

- **Rule/contract-level** (releasing a scientific contract; changing the
  equivalence CONVENTION or any verification rule): the rule-evolution human
  gate — held by the scientific lead, single-human BY DESIGN.
- **Entry-level** (retracting a profile-qualified catalog entry; changing a
  specific entry's equivalence identification; altering a benchmark's gold
  label; strict-view admission): NEVER a human-reviewed act. Entries are
  mechanical products of released rules; a retraction or re-identification is a
  re-verification / supersession EVENT flowing through the event-sourced write
  protocol, machine-attested, triggered by a rule release or a bug fix — humans
  change RULES, never individual verdicts (the constitution's LLM/human verdict
  boundary applies to both).
- **Administrative** (privacy/legal deletion): executed by the operator,
  tombstoned per the deletion clause below.

External contributors change NOTHING about this structure (lead ruling,
2026-07-24): contributions arrive as PRs, and the FINAL reviewer and the merge
action are the scientific lead's, permanently — no quorum, no independent-review
board, at any scale. Entry-level operations stay mechanical permanently (that is
the autonomy architecture, not a staffing accident).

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
- report/view generator version;
- `EvaluationIdentity` and `AcceptanceRecord` schema/policy versions;
- privacy and information-classification policy version.

A schema migration produces new presentation artifacts or a reversible migration
record; it does not mutate old artifacts. A change in a scientific definition or
acceptance condition requires a new profile version even if the data schema is
unchanged.

Old claims MUST remain replayable under their original versions while their
required evidence is privacy-admitted and available to the replaying role.
After governed deletion or irrecoverable loss, the claim identity, historical
asserted outcome, tombstone, availability state, and dependency impact remain
reconstructable, but the system MUST NOT claim that the unavailable evidence can
still be replayed. Current views MAY prefer newer results, but MUST expose the
historical result and the reason it was superseded or lost replay eligibility.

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
- internal deduplication depends on the product equivalence and product
  snapshot, while `THREE_DATABASE_UNMATCHED` depends on the three authenticated
  database role/profile manifests and their exact comparison evidence.

### 10.2 Revalidation triggers

Revalidation SHOULD be scheduled when:

- an engine bug is found;
- a dependency is retracted or corrected;
- a newer mathematical `VerificationProfile`, method-assurance profile, or
  purpose-specific acceptance policy is published and a current-policy view
  requires evaluation under it;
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
failed revalidation job has revalidation-job status `FAILED`. If an execution
attempt occurred, the job links its separate `ExecutionRunRecord` and that
record may have `EXECUTION_ERROR`, `RESOURCE_LIMIT`, or another final run
status; orchestration failure may leave no scientific run at all. Neither case
creates a contradiction or refutation without corresponding scientific
evidence.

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

Public exact-conformance collections and protected generator-evaluation
collections have different roles. Mathematical acceptance must remain publicly
replayable; protected fixtures assess proposal/search generalization only. An
exposure event, evaluator change, gold correction, parser change, or threshold
change creates a new evaluation identity and may require a successor snapshot.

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
- a three-database-relative status awaiting an exact category-reference
  comparison, or a verified category awaiting optional literature
  characterization.

An open-frontier record SHOULD link the current evidence, blockers, attempted methods,
and machine-readable next-task suggestions. This supports search without converting
absence of success into a negative claim.

## 13. Materialized views

Materialized views are cached answers derived from the ledger and artifacts. Examples
include:

- the current profile-qualified TQFT catalog under a chosen mathematical
  `VerificationProfile` and view-acceptance policy;
- all known presentations of one entity;
- all lattice proposals and evidence grades for a target TQFT;
- conditional experimental predictions, measurement routes, and available
  numerical or experimental evidence for a target or model;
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
- filtering by theory class, tangential structure, unitarity, semisimplicity,
  rank, fusion multiplicity, mathematical `VerificationProfile`, and
  method-assurance profile;
- retrieval of required, optional, available, missing, unsupported, and
  inapplicable topological data for a named request/target;
- traversal from target data to conditional physical predictions and actual
  measurements, or from measurements to compatible and excluded hypotheses,
  preserving the experimental subject, method, and unresolved alternatives;
- queries over unresolved, refuted, retracted, or contradictory records;
- export of a complete replay bundle for any exact or numerical claim;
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
- exact, numerical, experimental, and curated claims shown as different
  classes; a curated report of an experiment retains its source and access limits;
- claim lifecycle, exact or numerical outcome, evidence validity,
  current-policy coverage, and disagreement shown as separate axes;
- supporting evidence and separately asserted contrary claims or assessments;
- mathematical verification profile, method-assurance profile,
  purpose-specific acceptance policy, engine, dataset snapshot, and analysis
  versions;
- complete provenance and direct artifact links;
- predicted, simulated, and measured quantities distinguished, with the
  actual experimental task and model-to-system correspondence visible;
- known equivalences and the strength of their evidence;
- topological-data request coverage, including required missing or unsupported
  items;
- open questions and failed attempts;
- whether LLM assistance occurred anywhere in proposal or curation;
- concise mathematical values rendered from exact data, with exact source available.

Human-readable names and summaries are conveniences. Copying or editing them MUST NOT
alter the underlying entity, claim, or artifact.

<a id="16-future-material-realization-extension"></a>

## 16. Experimental connections and future material extension

Connecting theory, numerical studies, and experiments is a confirmed purpose
of the eventual database. Its outputs must include useful physical predictions
and measurement routes, their conditions, and evidence for or against the
resulting claims. The present work establishes these scientific connections;
it does not introduce experimental schemas, acquisition software, or a writer.

### Distinct realization paths

Real materials and quantum simulators do not share an interchangeable
model-to-system inference. Preserve the actual relation in each study:

| Path | Subject and required correspondence | Current scope |
|---|---|---|
| Real materials | A specified sample and its conditions; a proposed effective Hamiltonian needs evidence that it describes the relevant material degrees of freedom and energy scales | Retain the future connection and its separate claims. DFT combined with strong-correlation numerical methods is a later source of material-modeling evidence; its workflow, interfaces, and implementation are outside the current version |
| Quantum simulators | A physical device, its encoding, implemented controls, prepared states, and readout; relate the actual Hamiltonian, evolution, or operation to the intended one over the tested regime | Include these correspondence requirements in experiment-facing predictions. Select a concrete implementation and protocol only for a bounded study |

For a simulator, analog, digital, or combined implementation describes how
control is supplied. It does not determine whether the experiment addresses
equilibrium matter, a prepared wavefunction, driven dynamics, or a sequence
of operations. Device capabilities and the actual task must both be stated.
Material modeling, simulator calibration, numerical solution, and physical
measurement retain their separate evidence; one does not certify the others.
A direct comparison with a universal prediction can be retained while the
material-to-model relation remains unresolved; it does not establish that
particular model correspondence.

### Distinct experiments and claims

The following examples describe different scientific tasks, not a closed or
mutually exclusive classification. A study can contain several tasks and
must retain the evidence connecting them. No row is assigned exclusively to
an analog or digital implementation.

| Actual experimental task | What the data can address | Additional link needed for a stronger claim |
|---|---|---|
| Characterize a system or calibrate its controls/readout | Accessible degrees of freedom, parameter estimates, measurement response, and errors in a stated regime | Correspondence to the model and the validity of its low-energy description |
| Probe equilibrium or low-energy Hamiltonian physics | Spectral, thermodynamic, transport, or correlation evidence for the system under its actual conditions | Applicable phase predictions, finite-size/temperature analysis, and alternatives to topological order |
| Prepare and measure a target state | Properties of the achieved state, such as correlations, charge constraints, or an entanglement estimator | A ground-state or stable-phase claim additionally needs a relation to a Hamiltonian and evidence about its low-energy spectrum and robustness |
| Implement evolution or a response protocol | Dynamics under the implemented drive, quench, or pulse sequence, including its preparation and observation window | A topological interpretation needs a justified connection to the relevant low-energy excitations and discrimination from ordinary dynamics |
| Manipulate quasiparticles or perform fusion, braiding, or interferometry | Outcome probabilities or coherently resolved transformations for the implemented process | Identify the physical excitations and operation, errors, and any claimed protection; executing a prescribed categorical operation alone does not establish an emergent phase |

These distinctions matter even when the same observable name is used. A
gap inferred from a spectrum, an entropy inferred from state measurements,
and a programmed braid are different evidence objects. A state-preparation
experiment can be a valuable result without establishing a native
Hamiltonian's low-energy phase. For a concrete example of a study explicitly
organized around prepared topological states and controlled anyon operations,
see [Iqbal et al., arXiv:2305.03766](https://arxiv.org/abs/2305.03766).

### Connections the database must preserve

A useful experiment-facing entry connects the following, with missing links
visible rather than filled by a desired category label:

1. **Theoretical subject and prediction.** The verified target data actually
   used, physical enrichment or response input where needed, the predicted
   quantity, conventions, and applicability conditions. Category data do not
   specify every microscopic response or absolute energy scale.
2. **Physical correspondence.** The model, state, excitation, or operation
   addressed and its relation to the actual system. Material-model inference
   and simulator implementation use their own evidence paths above.
3. **Actual protocol and data.** Preparation, control/probe, readout, scales,
   and conditions used; raw data, calibration, uncertainties, and documented
   selection, postselection, or mitigation when relevant. Keep a proposed
   protocol distinct from an executed one.
4. **Extraction and assessment.** The analysis, numerical comparisons,
   dependencies, compatible alternatives, counterevidence, and claim scope.
   Reusing measurements to fit a model and assess it must remain visible; it
   is not independent confirmation by default.

The existing artifact, scoped-claim, provenance, and derived-view rules apply.
Do not encode physical measurements as `RawNumericalRun` artifacts or merge
experimental and ab initio evidence into one undifferentiated source. When
only a publication is available, retain a source-bound curated claim and its
data-access limits; never fabricate a replayable acquisition record. Exact
category identity and TQFT construction claims keep their original meaning.
Future material identifiers and external database links need versioned
provenance without changing the identity of linked category or model records.
The earlier extension's scientific subjects remain relevant: structure,
composition, preparation conditions, effective-model artifacts, and required
local degrees of freedom, filling, or microscopic symmetries. Their concrete
material representation is deferred with that extension.

### Required scientific outputs

The eventual database must support both a target-driven experimental question
and interpretation of observations that arrived without an assigned target:

- Given a target or candidate model, show conditional predictions, what
  preparation/control/readout they need, which numerical studies can test
  them, and which experimental realization paths have a justified mapping.
- Given an actual experiment, show the subject tested, measured quantities,
  applicable predictions, compatible or excluded hypotheses, and missing
  evidence. A best match among stored targets is not a unique identification.
- Show which parts of the target's topological data have evidence, which are
  only derived predictions, and which remain inaccessible or undetermined.
  Include shared-data dependence and useful discriminating follow-up, rather
  than one experimental success score.

These are linked views of scientific claims, not a new universal experiment
format. The [realization design](design/realization-protocol.md#physical-predictions-and-measurement-routes)
owns the physical prediction-to-measurement correspondence. Model fields
remain in the lattice contract; predictions, protocols, measurements, and
assessments remain separately linked objects. Concrete serialization follows
review of an actual study, and material DFT/strong-correlation integration
remains deferred.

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
9. What `EvaluationIdentity` and immutable `AcceptanceRecord` governed the
   decision, and is every required gate represented by explicit evidence in
   that acceptance attempt and still eligible at the query cutoff?
10. Did the real publication entry path preserve raw evidence and pass privacy,
    authorization, and claim--run closure checks?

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
