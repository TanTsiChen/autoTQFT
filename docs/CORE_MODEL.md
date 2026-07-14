# Core Scientific Model

Status: normative design specification  
Scope: canonical records, status vocabularies, artifact type names, collections,
views, and initial verification-profile prerequisites

## 1. Authority and extension

This document defines the single core vocabulary used by autoTQFT schemas and
APIs. The project constitution and scientific-evidence policy remain
higher-level authorities. Within the scope listed above, other documents MUST
reference this model rather than define parallel fields or enums.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are
normative. Every schema, predicate, outcome scheme, profile, and artifact type
MUST have a stable identifier and an explicit version. Extensions add new
versioned identifiers; they do not broaden an existing identifier silently.

## 2. Canonical claim envelope

A `ScientificClaim` is an immutable assertion made by one producer. It records
what that producer concluded; acceptance by a catalog is a separate,
policy-derived decision.

```text
ScientificClaim
  schema_id_and_version
  claim_id
  claim_class_id_and_version
  subject_refs[]
  proposition_id_and_version
  proposition_parameters
  object_refs_or_exact_value       # when the predicate has an object/value
  quantifier_scope
  assumptions[]
  asserted_outcome
    outcome_scheme_id_and_version
    value_or_axes
  epistemic_class_id_and_version
  method_ref
  evidence_refs[]
  run_ref                         # ExecutionRunRecord; required when run-produced
  governance_refs[]               # typed profiles, policies, analysis families,
                                  # collection/hypothesis snapshots, when applicable
  dependency_claim_refs[]
  dependency_artifact_refs[]
  producer_ref
  provenance_ref
  created_at
```

The following rules apply:

1. `subject_refs` MUST resolve to immutable artifacts, immutable presentation
   versions, or explicitly versioned entity metadata. A mutable display name is
   not a subject.
2. The proposition, parameters, object or value, scope, assumptions, and outcome
   together MUST be sufficient to reconstruct the asserted statement without
   prose.
3. Negative claims MUST state their quantifiers and domains. A claim about one
   supplied presentation MUST NOT be widened to an existence claim.
4. `evidence_refs` contain evidence offered for this assertion. Contrary
   evidence is represented by another claim or evidence assessment, not by
   editing this claim.
5. Reviews, disputes, supersession, retraction, evidence validity, and
   current-policy coverage are append-only records about a claim. They are not
   mutable fields in the claim envelope. Live view acceptance is derived;
   membership in a published snapshot is immutable in that snapshot's
   `CollectionManifest`.
6. Two producers MAY make distinct claims about the same proposition and
   evidence. A policy MAY deduplicate identical serialized assertions for
   display, but it MUST preserve provenance.

### 2.1 Claim classes and epistemic classes

`claim_class_id_and_version` identifies semantic content and its permitted
outcome scheme; `epistemic_class_id_and_version` identifies the assertion
route. They MUST NOT encode the same dimension. The initial claim-class
registry distinguishes at least:

```text
PREDICATE_EVALUATION
STRUCTURED_VALUE_ASSERTION
RELATION_ASSERTION
SEARCH_COVERAGE_ASSERTION
NOVELTY_ASSERTION
REALIZATION_EVIDENCE_ASSERTION
CURATED_CLASSIFICATION
ADMINISTRATIVE_ASSERTION
```

The initial registry MUST distinguish at least:

```text
RELEASED_EXACT_ENGINE
FORMAL_PROOF_ASSISTANT
HUMAN_MATHEMATICAL_ARGUMENT
RELEASED_NUMERICAL_PIPELINE
HUMAN_NUMERICAL_INTERPRETATION
LITERATURE_IMPORT
HUMAN_CURATION
HEURISTIC_OR_LLM_PROPOSAL
ADMINISTRATIVE_PROCESS
```

An epistemic class describes the assertion path, not whether a current view
accepts it. A view named **strict machine-exact** may admit only replayable
evidence checked by `RELEASED_EXACT_ENGINE` or a
`FORMAL_PROOF_ASSISTANT` kernel. Ordinary view policy may tighten this invariant
but MUST NOT broaden it. `HUMAN_MATHEMATICAL_ARGUMENT`, `LITERATURE_IMPORT`, and
curated assertions may enter separately named reviewed/curated views; they enter
the strict machine-exact view only after translation into evidence replayed by
an admitted exact path, producing a new claim. Producer identity, including LLM
involvement, remains separately recorded in provenance.

### 2.2 Outcome schemes

Formal mathematical propositions use:

```text
EXACT_SCIENTIFIC_OUTCOME@v1
  PROVED
  DISPROVED
  UNRESOLVED
```

These values are asserted outcomes. A later bug or dispute does not rewrite the
serialized value; lifecycle and validity records determine whether a current
view may rely on it.

Numerical realization assessments use the four axes defined by
`NUMERICAL_EVIDENCE_ASSESSMENT@v1`:

```text
direction:
  SUPPORTS_TARGET | DISFAVORS_TARGET | MIXED_EVIDENCE |
  NO_DIRECTIONAL_EVIDENCE | NOT_ASSESSED

discrimination:
  DISTINGUISHES_TARGET_WITHIN_TESTED_SET |
  COMPATIBLE_WITH_MULTIPLE_HYPOTHESES | TARGET_NOT_COMPATIBLE |
  NO_VALID_COMPARISON | NOT_ASSESSED

robustness:
  ROBUST_ACROSS_REGISTERED_ANALYSES | ANALYSIS_SENSITIVE |
  CONFLICTING_ANALYSES | NOT_ASSESSED

data_adequacy:
  ADEQUATE_FOR_REGISTERED_PROTOCOL | INSUFFICIENT_DATA |
  OUT_OF_DOMAIN | INVALID_OR_CORRUPT_DATA | NOT_ASSESSED
```

User-facing numerical summaries are derived by a named aggregation policy; they
are not additional atomic outcomes. Other claim classes MUST register their own
outcome scheme rather than reuse exact or numerical values approximately.

## 3. Orthogonal operational and view axes

The following axes are separate records. Implementations MUST NOT flatten them
into one status enum.

| Axis | Applies to | Initial values |
|---|---|---|
| Run status | one execution attempt, with `NOT_RUN` reserved for a derived requested-check view | `NOT_RUN`, `COMPLETED`, `INPUT_INCOMPLETE`, `INPUT_INVALID`, `UNSUPPORTED`, `RESOURCE_LIMIT`, `EXECUTION_ERROR`, `CANCELLED` |
| Applicability | predicate and subject | `APPLICABLE`, `INAPPLICABLE`, `APPLICABILITY_UNDETERMINED` |
| Claim lifecycle | one immutable claim, derived from events | `ACTIVE`, `SUPERSEDED`, `RETRACTED` |
| Evidence validity | claim evidence and dependencies | `VALID`, `UNDER_REVIEW`, `INVALIDATED`, `VALIDITY_UNDETERMINED` |
| Current-policy coverage | claim versus a selected current policy | `EVALUATED_UNDER_CURRENT_POLICY`, `NOT_EVALUATED_UNDER_CURRENT_POLICY` |
| Agreement | a proposition-equivalence set | `NO_CONFLICT_KNOWN`, `CONFLICTING_CLAIMS` |
| Revalidation job | one operational job | `NOT_REQUESTED`, `QUEUED`, `RUNNING`, `COMPLETED`, `FAILED`, `CANCELLED` |

`NOT_RUN` is a derived value for a requested check with no execution record; it
MUST NOT appear as `final_run_status` in an `ExecutionRunRecord`. A timeout or
exhausted search has run status `RESOURCE_LIMIT` and emits no new exact
scientific outcome. Only a completed registered method may assert exact
`UNRESOLVED`; the open-frontier view may of course remain unresolved when no
such claim exists.

`UNSUPPORTED` and `EXECUTION_ERROR` are run statuses, and `INAPPLICABLE` is an
applicability value. `UNDER_REVIEW` and `INVALIDATED` describe the evidence path,
not the historical asserted outcome. None implies `DISPROVED`. A failed
revalidation job likewise creates no scientific outcome unless a completed run
emits valid evidence for a new claim.

A new profile, aggregation policy, or hypothesis-set snapshot changes only
current-policy coverage. It does not change evidence validity or the meaning of
the older claim under its recorded scope. A relevant defect, retraction,
corruption, or invalidated dependency moves evidence to `UNDER_REVIEW` and may
move it to `INVALIDATED` after impact assessment.

## 4. Canonical artifact type names

Artifact type identifiers are versioned registry entries. The following
CamelCase names are the canonical display names for the initial core:

```text
SearchScope
ConstructionSpec
TheoryProposal
TheoryPresentation
CategoricalPresentation
TQFTPresentation
CompletionProblemSpec
WitnessCandidate
PresentationAssemblySpec
EquivalenceProposal
ProofCertificate
RefutationCertificate
EquivalenceCertificate
CoverageCertificate
TopologicalData
TopologicalDataRequest
TopologicalDataManifest
RealizationTargetSpec
RealizationSearchSpec
HamiltonianProposal
HamiltonianSpec
CompiledHamiltonian
ImplementationConformanceReport
NumericalRunSpec
RawNumericalRun
ExtractorSpec
ObservableEstimate
ObservableComparisonSpec
AnalysisFamily
AnalysisSpec
AnalysisResult
EvidenceAssessment
CollectionManifest
ReplayBundle
```

`TheoryPresentation` is an abstract envelope/query union. It cannot satisfy a
scientific profile without a concrete kind. The initial kinds
`CategoricalPresentation` and `TQFTPresentation` are strongly distinct and are
connected only by a registered construction claim. Their required contracts,
along with `CompletionProblemSpec` and `RealizationTargetSpec`, are defined in
[THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md).

`ScientificClaim`, `ExecutionRunRecord`, `ProvenanceRecord`, lifecycle events,
relation assertions, and entity handles are ledger records, not scientific
payload artifacts. Their canonical serialization is nevertheless immutable and
versioned. `ExecutionRunRecord` is the single identity referenced by every
run-produced claim; `RawNumericalRun` is numerical output payload, not run
identity.

```text
ExecutionRunRecord
  schema_id_and_version
  run_id
  run_kind
  method_and_environment_refs
  input_and_spec_refs[]
  output_artifact_refs[]
  final_run_status
  resource_and_timing_metadata
  producer_and_provenance_refs
```

Initial `run_kind` values cover proposal search, witness synthesis, exact
verification, compilation, implementation checking, numerical simulation,
observable extraction, analysis, and aggregation. Extensions add versioned
values. A finalized run record is immutable; queueing and retry state lives in
separate operational events.

For every run-produced claim, the system MUST validate a **claim--run closure**:

- `run_ref` resolves to the producing `ExecutionRunRecord`;
- `method_ref`, producer, and environment semantics agree with that run;
- each claim subject is a declared run input or output in a role permitted by
  the proposition schema, and each pre-existing dependency is a declared run
  input;
- every `evidence_ref` is role-bound in the run: pre-existing evidence consumed
  by the method is a declared input, while evidence created by the method is a
  declared output; a logical premise cited as evidence is also recorded in the
  appropriate dependency field;
- each newly produced object/value artifact, certificate, report, or assessment
  in the claim is in `output_artifact_refs`; and
- the proposition schema declares which input/output roles may serve as its
  subjects, objects, and evidence.

A merely completed but unrelated run or certificate cannot support the claim.
This closure is a write-time integrity constraint, not a view convention.

Legacy prose names map as follows and MUST NOT become additional schema types:

| Legacy name | Canonical name |
|---|---|
| `TheoryPresentation-IR` | `TheoryPresentation` |
| `CertificateCandidate` | `WitnessCandidate` |
| `EquivalenceCandidate` | `EquivalenceProposal` |
| `VerificationRun`, `VerificationRunRecord` | `ExecutionRunRecord` ledger record with exact-verification `run_kind` |
| `ExactTopologicalDataRecord` | `TopologicalData` |
| `Hamiltonian-IR` | `HamiltonianSpec` |
| `ImplementationConformance` | `ImplementationConformanceReport` |
| `CompiledModel` | `CompiledHamiltonian` |
| `RunSpec` | `NumericalRunSpec` when it specifies a numerical run |
| `RawRun`, `RawNumericalData` | `RawNumericalRun` |
| `RealizationClaim`, `ScopedRealizationClaim` | `ScientificClaim` with a registered realization proposition |

Artifact identity is byte-and-schema identity, not mathematical equivalence.
Gauge, relabeling, monoidal, braided, Morita, Witt, mirror, and physical-phase
relations remain separately typed claims.

## 5. Collections, views, and work queues

The following terms are normative:

- A **collection** is a governed membership series, such as a conformance suite,
  regression suite, evaluation benchmark, numerical corpus, or proposal archive.
- A **collection snapshot** is one immutable `CollectionManifest` with exact
  members, roles, parent snapshot, policy references, and digest.
- The **proposal archive** is the append-only scientific collection of registered
  proposals. Verification, refutation, or resolution does not remove a member.
- A **work queue** is an operational projection of tasks needing action. It may
  change without creating a scientific collection snapshot and MUST NOT be
  called the proposal archive. The older term `candidate pool` is deprecated;
  where encountered, it means the proposal archive, not a work queue.
- A **catalog view** is a deterministic policy-derived query over claims and
  artifacts, such as a profile-qualified, exactly refuted, conflicting, or
  open-frontier view. It has no manually edited membership.
- A **published catalog snapshot** is an immutable materialization of a catalog
  view at a declared ledger cutoff, using named profile, evidence-validity,
  current-policy-coverage, review, and aggregation policies. It may be
  distributed as a `CollectionManifest`, but its members MUST remain
  reproducible from the recorded view definition.

Manual inclusion and exclusion events apply only where a governed collection's
policy permits them. The proposal archive is inclusion-only: supersession,
retraction, tombstoning, or loss of availability never removes its historical
membership. Corrections to a catalog result modify the versioned view
inputs—by appending new claims, lifecycle, evidence-validity, review, dispute,
or other governance records—or modify the versioned view policy, then produce a
new view or published snapshot. They do not mutate claims or directly edit
catalog membership.

## 6. Initial profile prerequisite graph

Profiles aggregate atomic predicates; they do not form one universal ladder.
The initial semisimple lane MUST preserve the following distinct structures:

```text
BasedRingProfile
        |
        v
FusionCategoryProfile
  (full FusionCategoryPresentationSpec contract)
        |
        +--> PivotalFusionCategoryProfile
        |          |
        |          +--> SphericalFusionCategoryProfile
        |
        +--> UnitaryFusionCategoryProfile
        |    (compatible dagger/Hermitian structure and positivity)
        |
        +--> BraidedFusionCategoryProfile
                    |
                    +--> RibbonFusionCategoryProfile
                         (compatible twist, duality, and balancing)
                              |
                              +--> ModularTensorCategoryProfile
                              |    (Müger center equivalent to Vec)
                              |
                              +--> SlightlyDegenerateRibbonFusionCategoryProfile
                                   (Müger center equivalent to sVec)

UnitaryFusionCategoryProfile + ModularTensorCategoryProfile
  -> UnitaryModularTensorCategoryProfile

UnitaryFusionCategoryProfile
  + SlightlyDegenerateRibbonFusionCategoryProfile
  + explicit transparent-fermion predicates
  -> UnitarySuperModularCategoryProfile
```

The arrows mean logical prerequisites, not automatic inference from the node
above. For example, braiding does not imply unitarity, and sphericality does not
imply unitarity. A profile may require predicates from more than one branch. A
registered ribbon theorem may derive pivotal/spherical structure, but it emits
explicit dependent claims. Supplied unitary structure and existential
unitarizability are distinct propositions. The complete v1 contracts are in
[THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md).

The categorical DAG is not the lattice-entry gate. A separate
`TypedTQFTConstructionProfile@v1` requires a concrete `TQFTPresentation`, known
dimension and tangential structure, registered anomaly/invertible-sector
semantics, a registered construction or axiomatic specification, proved and
currently admissible premises, and a proved exact construction claim. A
backend-specific `LatticeRealizationAdmissionProfile` additionally consumes a
valid `RealizationTargetSpec`, a declared `TopologicalDataRequest` and coverage
state, and backend applicability predicates. Passing either profile is a scoped
admission claim, not a universal claim that the theory has a lattice
realization.

A checked center construction is a construction relation

```text
CategoricalPresentation + ConstructionSpec
  -> CategoricalPresentation of Z(C)
```

and is not a subclass edge. The output receives modular or unitary-modular
membership only after the corresponding output predicates or registered
construction theorem premises are proved.

A unitary super-modular category plus a fully registered extension/shadow,
spin-tangential, invertible-sector, and anomaly contract MAY construct a
specifically named `TQFTPresentation`. No spin-TQFT proved label is released
until those schemas and predicates exist; this is not a claim that all spin
TQFTs arise from one universal branch.

Nonsemisimple, nonunitary, higher-categorical, and other future lanes MUST add
new profiles and explicit prerequisite edges without changing these meanings.

## 7. View derivation rule

Every current badge or catalog entry is a rebuildable result of:

```text
claims at a declared ledger cutoff
+ profile and proposition registries
+ lifecycle and evidence-validity records
+ selected-policy coverage, review, and conflict policy
+ referenced collection and hypothesis snapshots
+ aggregation policy
= derived view result
```

The result MUST expose all referenced versions and the cutoff. No stored
`verified`, `refuted`, `current`, or `preferred` boolean is authoritative outside
that derivation.
