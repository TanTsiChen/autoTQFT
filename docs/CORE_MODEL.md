# Core Scientific Model

**Audience:** schema, verifier and knowledge-base designers
**Status:** draft exploratory model; no vocabulary here is released
**Purpose:** preserve scientific distinctions and explore future shared types

**On this page**

- [1. Authority and extension](#1-authority-and-extension)
- [2. Canonical claim envelope](#2-canonical-claim-envelope)
  - [2.1 Claim classes and epistemic classes](#21-claim-classes-and-epistemic-classes)
  - [2.2 Outcome schemes](#22-outcome-schemes)
- [3. Orthogonal operational and view axes](#3-orthogonal-operational-and-view-axes)
- [4. Canonical artifact type names](#4-canonical-artifact-type-names)
- [5. Collections, views, and work queues](#5-collections-views-and-work-queues)
- [6. Initial profile prerequisite graph](#6-initial-profile-prerequisite-graph)
- [7. View derivation rule](#7-view-derivation-rule)

Scope: canonical records, status vocabularies, artifact type names, collections,
views, and initial verification-profile prerequisites

Formal language below describes a possible future product contract, not the
current theory API or a first-research-release implementation checklist. The
[actual scientific owners](ARCHITECTURE.md#one-complete-category-through-the-actual-owners)
already implement proposal, complete verification, scoped identity and retained
evidence without this generic claim/run/registry layer. A new method uses those
boundaries; it does not require a new core type or rule-evolution decision.
The [first matrix release](ROADMAP.md#first-matrix-research-release) owns its
acceptance scope. Product views, writers and signatures remain separately
selected work; no draft type below activates them.

The [theory reconstruction study](design/theory-development-execution-plan.md#framework-mainline-reconstruction-study)
distinguishes category data, findings and methods as products; it does not select
this proposed registry or require new shared envelopes. The current exact formats
and evidence boundaries remain authoritative until a justified, reviewed change.

## 1. Authority and extension

This document proposes a candidate shared vocabulary for future autoTQFT
schemas and APIs. The project constitution and scientific-evidence policy remain
higher-level authorities. A canonical type has exactly one registered schema
owner. In this proposal, the core model would own shared envelopes,
cross-domain identifiers, outcome schemes, status axes and the ownership
registry; a delegated owner may define the fields of its registered domain
type. Other documents MUST reference that owner rather than define a parallel
envelope or enum.

The proposed ownership table below is not a running registry. Current physical
interfaces use their selected `harness/contracts/` schemas. Current category
input and evidence use the stage owners above, including
`prototype/autotqft/evidence/category_contract.py`, `verification/receipt.py`
and the retained-result readers. Historical `kb-entry` records do not supply a
current writer or category acceptance path; see the
[research/storage boundary](design/kb-schema-and-implementation.md#current-research-boundary).
If a future product adopts this vocabulary, its actual scientific and consumer
requirements must justify the chosen types and mapping; the whole table is not
a prerequisite to that decision.

| Owner | Canonical scope |
|---|---|
| `CORE` | `ScientificClaim`, `ExecutionRunRecord`, `EvaluationIdentity`, `AcceptanceRecord`, the shared `VerificationProfile`, `MethodAssuranceProfile`, and `MethodAssuranceEvidence` envelopes, shared governance/task records, cross-domain outcomes and statuses |
| `TYPE` | categorical, typed-TQFT, topological-data, realization-target, Hamiltonian scientific payload contracts |
| `WRITE` | `WriteIntent`, `AdmittedWriteEnvelope`, `LedgerCommitFrame`, `CommitReceipt`, canonical-byte protocol, and `ProjectionArtifact` payload |
| `PRIVACY` | `InformationClassification`, `PrivacyPolicyBasis`, `PrivacyAdmissionReceipt`, `AdmissionControlMetadataProfile`, `AdmissionControlMetadataProfileBasis`, `GenesisAdmissionScopeManifest`, static `EndpointProfile`, and endpoint-state governance |
| `TRUST` | named method-assurance profile instances and domain payloads, formal-kernel artifact schemas and manifests, `TrustedComputingBaseManifest`, `ReleaseCandidateBundle`, `GenesisReleaseBasis`, `GenesisApprovalRecord`, `ReleaseManifest`, authoritative-entry-point registry content, and incident/release procedures |
| `BENCH` | reference-source, convention-translation, fixture-input, oracle-expectation, fixture-derivation/review, collection-role, and benchmark-specific acceptance-profile payloads; not the shared `AcceptanceRecord` envelope |
| `RISKS` | `RiskControlRecord` payload and control workflow |

In the proposed registry, each type ID and version would bind one owner and
schema. It is not permission to add another registry around existing contracts.
A semantic change must preserve or explicitly change the affected scientific
meaning; an ordinary source-owner refactor does not itself require new artifact
versions or reminted completed data.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are
design intent in this draft. They are binding only where a committed validator,
hook or gate enforces them; versioned schema releases occur through the
rule-evolution gate. Every released schema, predicate, outcome
scheme, profile, and artifact type MUST have a stable identifier and an explicit
version. Extensions add new versioned identifiers; they do not broaden an
existing identifier silently.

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
  subject_domain_scope
  quantifier_spec
  assumptions[]
  asserted_outcome
    outcome_scheme_id_and_version
    value_or_axes
  epistemic_class_id_and_version
  mathematical_verification_profile_refs[]
  method_ref                       # versioned algorithm or submission route
  method_assurance_profile_ref
  method_assurance_evidence_ref    # optional only where the profile permits
  evidence_refs[]
  run_ref                         # ExecutionRunRecord; required when run-produced
  governance_refs[]               # policies, analysis families, and
                                  # collection/hypothesis snapshots, when applicable
  dependency_claim_refs[]
  dependency_artifact_refs[]
  producer_ref
  provenance_ref
  created_at
```

`subject_domain_scope` identifies what objects or data the assertion ranges
over, such as one concrete presentation, one declared equivalence class, one
`CompletionProblemSpec`, an enumerated finite search domain, a bounded parameter
region, or a finite numerical dataset. `quantifier_spec` separately records
`GROUND`, `EXISTS`, or `FOR_ALL`, its bound variables, and exact domain refs.
Profile membership is a proposition ID/parameter, not a scope or quantifier.
`quantifier_spec` is the sole logical-quantifier owner: the registered
`proposition_id_and_version` defines an open predicate/relation schema and role
signature, while a problem/spec artifact defines variables, exact domains,
bounds, and constraints. Neither may redundantly encode `GROUND`, `EXISTS`, or
`FOR_ALL`. Write validation rejects a mismatch among proposition roles,
problem variables, and the claim's quantifier bindings.

A registered predicate MAY perform a deterministic finite fold over members of
one content-addressed composite subject, such as all entries in a fixed profile
matrix or request manifest. Those members are not claim-level exposed variables;
the resulting membership/coverage claim is `GROUND`, and the predicate registry
must declare the fold and checked coverage. This exception cannot hide an
open-ended completion, search domain, or alternative presentation: variables
outside the fixed subject remain bound only by `quantifier_spec`.

The following rules apply:

1. `subject_refs` MUST resolve to immutable artifacts, immutable presentation
   versions, or explicitly versioned entity metadata. A mutable display name is
   not a subject.
2. The proposition, parameters, object or value, scope, quantifier, assumptions, and outcome
   together MUST be sufficient to reconstruct the asserted statement without
   prose.
3. Negative claims MUST state their quantifiers and domains. A claim about one
   supplied presentation MUST NOT be widened to an existence claim.
4. `evidence_refs` contain evidence offered for this assertion. Contrary
   evidence is represented by another claim or evidence assessment, not by
   editing this claim.
5. Reviews, disputes, supersession, retraction, evidence validity, evidence
   availability, and current-policy coverage are append-only records about a
   claim. They are not mutable fields in the claim envelope. Live view acceptance is derived;
   membership in a published snapshot is immutable in that snapshot's
   `CollectionManifest`.
6. Two producers MAY make distinct claims about the same proposition and
   evidence. A policy MAY deduplicate identical serialized assertions for
   display, but it MUST preserve provenance.
7. Mathematical verification profiles and method-assurance profiles occupy
   distinct role-tagged fields. `method_ref` identifies what process was used;
   it does not imply an assurance level. Every claim binds one explicit
   method-assurance profile. Its assurance-evidence reference may be absent only when
   that profile explicitly represents an unassured proposal, import, or human
   assertion that no machine-authoritative view can admit.
8. Rechecking the same proposition through a stronger or different method
   creates a new immutable claim with its own route, assurance profile, run,
   evidence, producer, and provenance. It never edits the earlier claim or
   attaches Lean authority retroactively.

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
`FORMAL_PROOF_ASSISTANT` kernel **and** complete, statement-bound
`MethodAssuranceEvidence` satisfying a released profile whose requirements are
at least TRUST level 2. Epistemic class, replayability, or producer identity
alone is insufficient. Ordinary view policy may tighten this invariant but
MUST NOT broaden it. `HUMAN_MATHEMATICAL_ARGUMENT`, `LITERATURE_IMPORT`, and
curated assertions may enter separately named reviewed/curated views; they enter
the strict machine-exact view only after translation into evidence replayed by
an admitted exact path, producing a new claim. Producer identity, including LLM
involvement, remains separately recorded in provenance.

`FORMAL_PROOF_ASSISTANT` is a backend-neutral storage class, not a claim that
all proof assistants or execution modes have equal authority. The initial
external exact route uses
`SeparatedExactCertificateCheckerProfile@v1`; a claim of independent level-3
assurance requires the distinct `IndependentExactCrossCheckProfile@v1` after
that profile is qualified and released. The initial
named formal method profile is `Lean4FormalKernelProfile@v1`, and a
**Lean-formal** view admits only claims with complete Lean
`MethodAssuranceEvidence`, including every required fresh and independent
replay under that profile.
`RELEASED_EXACT_ENGINE` results, including exact Python/CAS or Rust
computations, may enter the broader strict machine-exact view at their
achieved assurance level but cannot be projected into the Lean-formal view.
Sufficient exact evidence is not pending formalization; the Lean-formal view
is selected only for a claim requiring that additional assurance.
Additional formal backends receive distinct method profiles and evidence; they
do not overwrite or impersonate a Lean result.
(ADR 0012 selected the original Julia exact stack; accepted ADR 0052 now makes
Python the default control plane and retains Julia/native exact or independent
kernels behind narrow proposition-scoped boundaries. Language choice changes
no evidence class or assurance rung.)

Normative terminology reserves **Lean-formal** and **formal-kernel** for claims
that actually satisfy the corresponding method-assurance profile. The broader
machine-readable layer is called an **exact specification**, and results from
an admitted non-kernel checker are **exact mathematical claims**. A generic
exact verdict MUST NOT acquire formal-kernel authority through an informal use
of the word "formal."

Formal-kernel assurance profiles are TRUST-owned method/evidence policy and are
not instances of the mathematical `VerificationProfile` envelope defined in
Section 6. A claim separately binds, for example, the mathematical
`BasedRingProfile@v1` and the assurance method
`Lean4FormalKernelProfile@v1`; neither identifier encodes the other.

### 2.2 Outcome schemes

Machine-specified exact mathematical propositions use:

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

Hamiltonian implementation and software-conformance propositions use a
separate scheme:

```text
IMPLEMENTATION_CONFORMANCE_OUTCOME@v1
  SATISFIED
  VIOLATED
  INDETERMINATE
```

Each such assertion states whether its method is an exact symbolic proof, an
exact check over an enumerated finite scope, or a numerical comparison under a
declared tolerance. It MUST NOT borrow `PROVED` merely because an implementation
test completed, and it MUST NOT borrow the realization-evidence axes for a
software property.

Operational investigation and repair records use administrative event or
assessment values, not scientific outcomes. The initial vocabulary includes
`DIAGNOSIS_SUPPORTED`, `DIAGNOSIS_NOT_SUPPORTED`,
`DIAGNOSIS_RETRACTED`, `REPAIR_VERIFIED`, `REPAIR_NOT_VERIFIED`, and
`NO_CHANGE_JUSTIFIED`. These values cannot prove or refute a mathematical or
physical proposition.

Admission gates use a separate operational result scheme:

```text
ACCEPTANCE_GATE_RESULT@v1
  PASS
  FAIL
  NOT_RUN
  STALE
  INCOMPLETE
  ERROR
  CANCELLED
```

Only an explicit `PASS` with the required identity and evidence may satisfy a
gate in one immutable acceptance attempt. Conditional applicability is resolved
when the versioned acceptance policy constructs the required-gate set; an
omitted gate is not treated as implicitly inapplicable or passing. Current live
eligibility is derived separately at a declared cutoff.

## 3. Orthogonal operational and view axes

The following axes are separate records. Implementations MUST NOT flatten them
into one status enum.

| Axis | Applies to | Initial values |
|---|---|---|
| Run status | one recorded execution attempt | `COMPLETED`, `INPUT_INCOMPLETE`, `INPUT_INVALID`, `UNSUPPORTED`, `RESOURCE_LIMIT`, `EXECUTION_ERROR`, `CANCELLED` |
| Requested-check view | one requested method/subject pair at a declared cutoff | `NOT_RUN`, `HAS_RUN` |
| Applicability | predicate and subject | `APPLICABLE`, `INAPPLICABLE`, `APPLICABILITY_UNDETERMINED` |
| Claim lifecycle | one immutable claim, derived from events | `ACTIVE`, `SUPERSEDED`, `RETRACTED` |
| Evidence validity | claim evidence and dependencies | `VALID`, `UNDER_REVIEW`, `INVALIDATED`, `VALIDITY_UNDETERMINED` |
| Evidence availability | referenced evidence at a declared cutoff and access context | `AVAILABLE`, `ACCESS_RESTRICTED`, `GOVERNED_UNAVAILABLE`, `MISSING_OR_CORRUPT` |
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

Evidence availability is not evidence validity. `ACCESS_RESTRICTED` evidence may
remain valid and replayable by an authorized path; `GOVERNED_UNAVAILABLE`
records authorized deletion or irreversible withdrawal; `MISSING_OR_CORRUPT`
is an integrity incident. The latter two cannot satisfy live replay or
publication gates that require the evidence, but neither rewrites the old
asserted outcome.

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
CanonicalInputBridge
TrustedChallengeStatement
EquationInstanceManifest
FormalObligationCoverageManifest
FormalEnvironmentManifest
FormalDeclarationEvidence
AxiomDependencyClosureManifest
FormalSemanticCrosswalk
MethodAssuranceEvidence
TopologicalData
TopologicalDataRequest
TopologicalDataManifest
RealizationTargetSpec
RealizationSearchSpec
HypothesisSetSnapshot
LatticeBackendContract
HamiltonianProposal
HamiltonianAssemblySpec
HamiltonianSpec
HamiltonianInstantiationSpec
CompilationSpec
CompiledHamiltonian
ImplementationConformanceSpec
ImplementationConformanceReport
NumericalCampaignSpec
ReproducibilityPolicy
NumericalRunSpec
RawNumericalRun
ConvergenceAssessment
ExtractorSpec
ObservableEstimate
ObservableComparisonSpec
AnalysisFamily
AnalysisSpec
AnalysisResult
EvidenceAssessment
AdaptiveSelectionHistory
ParameterRegionSpec
PerturbationFamilySpec
TrustedComputingBaseManifest
EndpointProfile
GenesisAdmissionScopeManifest
ReleaseCandidateBundle
GenesisReleaseBasis
ReleaseManifest
AuthoritativeEntryPointRegistry
TaskProtocolRegistry
ExecutionCheckpoint
RawExecutionArtifact
ProjectionArtifact
DiagnosticHypothesis
RepairProposal
NoChangeAssessment
Lesson
CollectionManifest
ReferenceSourceRecord
ConventionTranslation
FixtureInput
OracleExpectation
FixtureDerivation
FixtureAssuranceReview
ReplayBundle
```

`TheoryPresentation` is an abstract envelope/query union. It cannot satisfy a
scientific profile without a concrete kind. The initial kinds
`CategoricalPresentation` and `TQFTPresentation` are strongly distinct and are
connected only by a registered construction claim. Their required contracts,
along with `CompletionProblemSpec` and `RealizationTargetSpec`, are defined in
[THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md).

The following are canonical ledger, registry, or write-control records rather
than scientific payload artifacts: `ScientificClaim`, `ExecutionRunRecord`, `ProvenanceRecord`,
`EvaluationIdentity`, `AcceptanceRecord`, `VerificationProfile`,
`MethodAssuranceProfile`, `GovernanceEventRecord`, `GenesisApprovalRecord`, `WriteIntent`,
`AdmittedWriteEnvelope`, `LedgerCommitFrame`, `CommitReceipt`,
`IncidentRecord`, `TaskStateRecord`,
`InformationClassification`, `PrivacyAdmissionReceipt`,
`EndpointStateAssessment`, `RiskControlRecord`, relation assertions, and entity
handles. Their canonical serialization is nevertheless immutable and
versioned.
`ExecutionRunRecord` is the single identity referenced by every run-produced
claim; `RawNumericalRun` is numerical output payload, not run identity.
`RawExecutionArtifact` is the generic non-lossy payload for execution output not
covered by a more specific artifact type. A `ProjectionArtifact` is a bounded
view and cannot replace its source.

The formal and coverage artifacts have noninterchangeable roles:

- `CanonicalInputBridge` binds canonical artifact bytes to the formal value
  used in a theorem;
- `TrustedChallengeStatement` binds the reviewed statement independently of a
  submitted proof;
- `EquationInstanceManifest` accounts for every concrete equation instance in
  one exact batch predicate;
- `FormalObligationCoverageManifest` accounts for which atomic propositions or
  data fields have formal-kernel evidence;
- `CoverageCertificate` proves a bounded enumeration or search-coverage claim;
- `TopologicalDataManifest` accounts for requested scientific data; and
- current-policy coverage is a derived status axis, not an artifact.

No one of these may satisfy a reference role assigned to another. CORE is the
single schema owner for the shared `MethodAssuranceProfile` and
`MethodAssuranceEvidence` envelopes defined below. TRUST owns named profile
instances, their domain payloads, and the formal artifact schemas and manifests,
including `FormalSemanticCrosswalk`. The relevant mathematical domain owner
owns only the referenced domain-semantic payloads and co-approves crosswalk
content; co-approval does not create a second schema owner.

The BENCH-owned T0 payloads keep source provenance, convention translation,
fixture bytes, oracle expectations, derivations, and assurance reviews
separate. In particular, an `OracleExpectation` is not a `ScientificClaim` and
does not assert that a checker ran or passed; an observed conformance result
must be produced later through the ordinary run/evidence/claim path.

```text
ExecutionRunRecord
  schema_id_and_version
  run_id
  run_kind
  method_and_environment_refs
  evaluation_identity_refs[]
  input_and_spec_refs[]
  output_artifact_refs[]
  final_run_status
  resource_and_timing_metadata
  producer_and_provenance_refs
```

Proposed `run_kind` values cover proposal search, witness synthesis, exact
verification, compilation, implementation checking, numerical simulation,
observable extraction, analysis and aggregation. LLM proposal, reasoning and
candidate-local method revision are legitimate untrusted research activities,
not exclusively rule-evolution work. The current
[method-research boundary](design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
records their actual inputs, outputs and failures without requiring this generic
record. Neither an LLM conclusion nor successful experimental execution changes
trusted acceptance. A finalized scientific run record is immutable; operational
queueing and retry state remains separate.

An `EvaluationIdentity` binds every verdict-changing evaluator component:

```text
EvaluationIdentity
  schema_id_and_version
  evaluation_identity_id
  evaluation_kind_and_version
  evaluator_source_and_build_digest
  verdict_dependency_closure_manifest_ref
  parser_canonicalizer_and_registry_refs[]
  fixture_input_and_policy_refs[]
  threshold_tolerance_and_aggregation_refs[]
  relevant_environment_and_backend_ref
  required_output_contract_ref
```

The registry envelope attaches a content digest computed over the canonical
identity payload above; the digest is not a field hashed into itself.

`MethodAssuranceProfile` specifies evidence authority independently of the
mathematical `VerificationProfile` and independently of the asserted outcome:

```text
MethodAssuranceProfile
  schema_id_and_version
  method_assurance_profile_id_and_version
  profile_owner_id
  applicable_epistemic_class_refs[]
  required_method_family_ref
  required_evidence_role_contract_refs[]
  input_statement_and_coverage_binding_contract_refs[]
  independence_requirement_refs[]
  trusted_computing_base_policy_ref
  dependency_and_axiom_policy_ref
  replay_requirement_refs[]
  assurance_aggregation_rule_ref
  nonacceptance_semantics_ref
  domain_assurance_payload_refs[]
```

`MethodAssuranceEvidence` is the canonical evidence artifact referenced by a
claim. It binds a statement without referring back to the claim ID, avoiding a
content-digest cycle:

```text
MethodAssuranceEvidence
  schema_id_and_version
  method_assurance_evidence_id
  method_assurance_profile_ref
  method_ref
  evaluation_identity_refs[]
  claim_statement_binding_digest
  subject_proposition_scope_quantifier_and_assumption_binding_refs[]
  mathematical_verification_profile_refs[]
  canonical_input_bridge_refs[]
  evidence_role_artifact_refs[]
  component_results[]
    requirement_ref
    result                         # PASS | FAIL | INCOMPLETE
    evidence_and_run_refs[]
  trusted_computing_base_and_environment_refs[]
  dependency_and_axiom_closure_refs[]
  producer_and_provenance_refs[]
```

The statement binding covers the exact subject, proposition and parameters,
object/value when present, scope, quantifier, assumptions, asserted outcome,
and mathematical-profile bindings. It excludes evidence, producer, timestamps,
and the claim ID. A `MethodAssuranceEvidence` payload is not a scientific claim
and cannot change an outcome; it demonstrates only which assurance requirements
were achieved for the bound statement. Evidence containing a required `FAIL` or
`INCOMPLETE` component may document a diagnostic attempt but cannot close a
claim under that profile; a genuinely lower achieved route uses its own
versioned method-assurance profile rather than weakening the target profile. A
Lean specialization references the
formal input bridge, trusted challenge, equation and formal-obligation
manifests, formal environment, declaration evidence, axiom/dependency closure,
semantic crosswalk, and required replay runs. The later authoritative write's
`CommitReceipt` separately proves that claim--run--evidence closure passed.

An `AcceptanceRecord` is one immutable attempt to decide one declared purpose.
Benchmark, release, claim-publication, and view-publication profiles may require
different purpose-specific fields, but all use this shared envelope:

```text
AcceptanceBasis =
  LedgerCutoffBasis
    ledger_identity
    ledger_cutoff
  | GenesisReleaseBasisRef
    genesis_release_basis_ref
```

`GenesisReleaseBasisRef` exists only to break the one-time circularity in
releasing the first ledger together with the minimum semantics and governance
needed to interpret it. It cannot be used for scientific-claim acceptance,
strict-view publication, later releases, or a second ledger genesis. The TRUST
owner defines its candidate-bundle, approval, scope, and consumption rules.

A `LedgerCutoffBasis` is valid only when the referenced cutoff belongs to a
ledger whose genesis-consumption head already identifies an authoritative
genesis release manifest and whose selected policy versions are released and
eligible at that cutoff. A cutoff in a merely candidate ledger prefix is not an
ordinary basis. Before the atomic genesis-manifest/consumption commit, the only
permitted acceptance basis is the scoped `GenesisReleaseBasisRef`, and only for
its registered P3a-R release purposes. (Phase id historical; genesis is ROADMAP I.h under ADR 0003/0014/0015/0016.) The first possible ordinary cutoff basis
is at or after that successful consumption commit.

```text
AcceptanceRecord
  schema_id_and_version
  acceptance_record_id
  purpose_id_and_version
  subject_refs[]
  acceptance_profile_and_policy_refs[]
  purpose_extension_refs[]       # immutable payloads registered by the purpose owner
  authoritative_entry_point_ref
  evaluation_identity_refs[]
  input_and_collection_snapshot_refs[]
  attempt_basis                    # AcceptanceBasis
  gate_results[]
    gate_id_and_version
    evaluation_identity_ref
    expected_output_contract_ref
    result                       # ACCEPTANCE_GATE_RESULT
    observed_evidence_run_and_receipt_refs[]
    evidence_validity_at_attempt
    evidence_availability_at_attempt
      value
      access_context_and_role_ref
  overall_decision              # ACCEPTED | REJECTED | INCOMPLETE
  producer_and_review_refs[]
  created_at
```

Every gate's evaluator reference MUST occur in the record-level identity set,
its expected-output contract MUST match that identity, and each observed item
MUST occupy a role allowed by the gate contract. Cross-pairing evidence from one
gate with another evaluator is invalid. Availability is assessed in the exact
role/access context required by that gate; evidence restricted from a public
viewer may still pass a protected evaluator gate, but an unauthorized or
unavailable evaluator path may not.

Gate results and the decision never mutate. `PASS` means that the named gate
passed for the exact bound inputs and identities at `attempt_basis`; it does not
mean perpetually current. Except for the consumed genesis release basis, the
basis is a ledger cutoff. Live eligibility is a derived view over the
immutable record plus later evidence-validity, evidence-availability,
release-state, privacy, exposure, dependency, risk-control, waiver, approval,
and selected-policy events at a declared query cutoff. Missing evidence cannot
be represented as accepted, and a later stale, unavailable, or invalid
dependency does not rewrite the historical `PASS`.

Shared governance and resumable-task records use:

```text
GovernanceEventRecord
  schema_id_and_version
  event_id_and_type
  actor_and_role_refs[]
  affected_record_refs[]
  reason_and_evidence_refs[]
  authorization_and_review_refs[]
  causal_hypothesis_or_supersedes_refs[]
  basis_ledger_cutoff

TaskStateRecord
  schema_id_and_version
  task_state_record_id
  task_id
  predecessor_state_ref
  task_spec_and_input_refs[]
  policy_permission_and_entry_point_refs[]
  base_ledger_cutoff
  task_phase_id_and_version
  completed_obligation_refs[]
  remaining_obligation_ids[]
  checkpoint_ref
  state                         # QUEUED | RUNNING | WAITING | BLOCKED |
                                # COMPLETED | FAILED | CANCELLED | EXPIRED
  state_reason_and_evidence_refs[]
  expiry_condition
  created_at
```

`basis_ledger_cutoff` records the state on which the submitter acted. The ledger
envelope and `CommitReceipt`, not the caller-supplied event payload, attach the
new commit position. This keeps canonical intent bytes independent of the
position assigned atomically during commit.

A versioned `TaskProtocolRegistry` defines task kinds, phase IDs, entry
preconditions, obligation IDs, completion predicates, allowed successor phases,
checkpoint schemas, and terminal states. Each task has a named state head.
Publishing a successor `TaskStateRecord` supplies the current head as both
`predecessor_state_ref` and the `WriteIntent` expected head; compare-and-swap
selects one successor without mutating or deleting competing records. Current
recoverable state is the head visible at the requested cutoff, never the record
with the latest wall-clock timestamp. Genesis uses an explicit absent-head
value. `COMPLETED` is valid only when the registry's completion predicate proves
all required obligations from durable refs; a provider finish event, empty
remainder list supplied without evidence, or checkpoint cannot satisfy it.

An `ExecutionCheckpoint` is an immutable, non-authoritative payload referenced
by a `TaskStateRecord`. It binds its task/run specification, inputs, policies,
base cutoff, phase, completed and remaining obligations, checkpoint schema,
parent checkpoint, and expiry. Resume revalidates those identities. A checkpoint
can avoid repeating computation; it cannot grant scientific or publication
authority.

An immutable `IncidentRecord` is a stable root:

```text
IncidentRecord
  schema_id_and_version
  incident_id
  initial_incident_class_and_severity
  discovery_evidence_refs[]
  restricted_forensic_root_refs[]
  opening_actor_and_provenance_refs[]
  discovery_basis_ledger_cutoff
  created_at
```

Typed `GovernanceEventRecord`s append severity
assessments, containment changes, scientific blast-radius assessments,
remediation/revalidation links, closure, and reopening against that same root.
Current incident state is derived at a cutoff; no containment or closure field
is updated in place. Sensitive forensic payloads remain separately classified
artifacts rather than fields copied into the root or events.

`resource_and_timing_metadata` is descriptive telemetry, not a scientific
acceptance or stopping rule. A run specification defines what completion means.
If an LLM, solver, analysis, or batch reaches a context, output, time, or platform
limit before that contract is met, the run is resource-limited or otherwise
operationally incomplete even if the backend returned normally. Safe partial
outputs may be retained, but they do not establish task/search coverage. Cost
alone MUST NOT silently narrow the declared run specification; an intentional
scope change creates a new versioned specification.

For every run-produced claim, the system MUST validate a **claim--run closure**:

- `run_ref` resolves to the producing `ExecutionRunRecord`;
- `method_ref`, producer, and environment semantics agree with that run;
- every mathematical verification-profile reference and the
  `method_assurance_profile_ref` resolves to the exact released version used by
  the run, and the assurance profile permits the claim's epistemic class and
  method family;
- if the method-assurance profile requires machine assurance, the
  `method_assurance_evidence_ref` MUST be present; absence is valid only when
  the profile explicitly permits an unassured proposal/import/human route, the
  epistemic class agrees, and every machine-authoritative view rejects it;
  evidence supplied where a profile forbids or cannot interpret it is also
  rejected;
- when present, the `method_assurance_evidence_ref` binds the claim's canonical statement,
  asserted outcome, mathematical-profile versions, assurance-profile version,
  method, evaluator identities, and required replay runs; every required
  assurance component is affirmatively complete under the profile's
  aggregation rule;
- every method-assurance role artifact is a declared role-appropriate run input
  or output, and referenced replay runs and environments agree with the bound
  evaluation identities;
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

Historical design names map as follows within this proposal. This table is not
a runtime alias, compatibility adapter or current schema-migration requirement:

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
ADR 0016 selects `Aut(N) ⋉ Gauge` for its entry identity. That scientific
equivalence does not imply an implemented complete quotient in every domain:
current selected scalar identities and matrix comparisons have their own
qualified scopes. A complete verified matrix presentation can be retained with
identity unresolved; it is not thereby a proved distinct category.

## 5. Collections, views, and work queues

Within a `RELEASED` L1 version, the following terms are normative; in this draft
they are proposed meanings for implementation and fixture experiments:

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
  method-assurance/evidence, evidence-availability,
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
CORE owns their common immutable registry envelope:

```text
VerificationProfile
  schema_id_and_version
  profile_id_and_version
  profile_owner_id
  intended_structure_id_and_version
  prerequisite_profile_refs[]
  required_input_contract_refs[]
  applicability_contract_ref
  atomic_predicate_refs[]
  predicate_aggregation_rule_ref
  allowed_mathematical_evidence_semantics_refs[]
  nonacceptance_semantics_ref
  domain_requirement_payload_refs[]
```

Only prerequisite edges are stored in the envelope; successor/derived-profile
edges are computed from the registry so adding a child never changes a released
parent. Each domain owner controls only its typed requirement payloads and
registered predicates. It cannot redefine the shared envelope or the
cross-domain outcome/status meanings.

`predicate_aggregation_rule_ref` contains only the mathematical logic for
combining applicability and atomic predicates. The allowed-evidence field names
backend-neutral witness, counterexample, obstruction, or coverage semantics.
Concrete certificate encodings, proof-assistant backends, replay procedures,
trusted dependencies, and assurance thresholds belong only to
`MethodAssuranceProfile`; adding a method backend never revises a mathematical
profile for that reason alone.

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

The retained classification scope includes slightly-degenerate and
super-modular structures, separately from the later spin-TQFT and fermionic
realization interpretation. This graph states the intended mathematical
distinctions, not that every branch is implemented for arbitrary multiplicity.
Actual predicates and receiving scopes are owned by
[categorical refinements](design/categorical-refinement-profiles.md) and
[Status](../STATUS.md). Complete N/F or N/F/R alone does not establish these
additional structures or exhaustive classification.

The arrows mean logical prerequisites, not automatic inference from the node
above. For example, braiding does not imply unitarity, and sphericality does not
imply unitarity. A profile may require predicates from more than one branch. A
registered ribbon theorem may derive pivotal/spherical structure, but it emits
explicit dependent claims. Supplied unitary structure and existential
unitarizability are distinct propositions. The scientific-contract draft is in
[THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md).

In particular, `UnitaryModularTensorCategoryProfile` is not the set-theoretic
intersection of two claims about independently chosen structures. The unitary
and modular branches must refer to the same presentation, field/embedding,
bases, dagger, and Hermitian metrics, and must satisfy registered cross-branch
compatibility predicates for braiding, twist, duality, and ribbon data. A
registered theorem may discharge those predicates only through an explicit
theorem-application certificate with checked premises.

Per [ADR 0004](decisions/0004-tqft-boundary-and-realizations.md), a
`UnitaryModularTensorCategoryProfile` together with the chiral central charge `c`
*is* the (2+1)d TQFT object on the unitary branch (the classified deliverable
spans unitary and non-unitary, ADR 0011/0013); the `TypedTQFTConstructionProfile` /
`TQFTPresentation` below are its field-theory *presentation* layer, and a lattice
model is its *realization*. Under
[ADR 0055](decisions/0055-category-to-lattice-research-and-incremental-ed-design.md),
a realization study can consume one suitably qualified target while theory
development continues. Global catalogue completion is a separate claim.
The [realization design](design/realization-protocol.md) distinguishes
confirmed scientific requirements from concrete interfaces and protocols
that remain to be confirmed.

The categorical DAG is not the lattice-entry gate. A separate static
`TypedTQFTConstructionProfile@v1` requires a concrete `TQFTPresentation`, known
dimension and tangential structure, registered anomaly/invertible-sector
semantics, a registered construction specification, exact premise claims, and a
`PROVED` exact construction claim. Its membership claim is an
immutable mathematical assertion under those recorded dependencies; current
evidence validity and policy eligibility are separate view axes.

A backend-specific `LatticeRealizationAdmissionProfile` is an operational
acceptance policy. It constructs a required-gate set over live eligibility of
the typed-TQFT claim and its dependencies, a valid `RealizationTargetSpec`, a
declared `TopologicalDataRequest` and coverage state, privacy/integrity gates,
and backend applicability predicates, then emits an `AcceptanceRecord`.
Admission is scoped authorization to enter that backend, not a scientific
claim that the theory has a lattice realization.

This target admission boundary is distinct from a numerical backend's ability
to solve a specified Hamiltonian without a target comparison. Existing
artifact names do not imply that their concrete realization schemas, evidence
profiles, or writers have been implemented or qualified.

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

Nonsemisimple, higher-categorical, and other future lanes MUST add
new profiles and explicit prerequisite edges without changing these meanings
(non-unitary profiles are not a future lane: they are classified in v1 per
ADR 0011).

## 7. View derivation rule

Every current badge or catalog entry is a rebuildable result of:

```text
claims at a declared ledger cutoff
+ mathematical-profile, proposition, and method-assurance registries
+ statement-bound method-assurance evidence and derived achieved assurance
+ lifecycle, evidence-validity, and evidence-availability records
+ selected-policy coverage, review, and conflict policy
+ referenced collection and hypothesis snapshots
+ aggregation policy
= derived view result
```

The result MUST expose all referenced versions, the cutoff, the method route,
and the assurance actually achieved. A profile-frontier badge without its
assurance route is incomplete: external level-2, external level-3, and
Lean-formal results remain distinguishable even when they assert the same
mathematical outcome. No stored `verified`, `refuted`, `current`, or `preferred`
boolean is authoritative outside that derivation.
