# Verifier Trust, Release, and Incident Policy

**Audience:** verifier, release and scientific-trust contributors
**Status:** draft future-policy design; no verifier release process exists yet
**Purpose:** collect trust failures and candidate controls for later executable slices

<details>
<summary><strong>Contents</strong></summary>

- [1. Purpose](#1-purpose)
- [2. Authority is an evidence-bearing path](#2-authority-is-an-evidence-bearing-path)
- [3. Trusted computing base](#3-trusted-computing-base)
- [4. Evaluation identity and acceptance records](#4-evaluation-identity-and-acceptance-records)
- [5. Assurance and independence levels](#5-assurance-and-independence-levels)
  - [5.1 Lean 4 formal-kernel profile](#51-lean-4-formal-kernel-profile)
- [6. Verifying the verifier](#6-verifying-the-verifier)
- [7. Real production-path obligation](#7-real-production-path-obligation)
- [8. Raw artifacts, execution state, and projections](#8-raw-artifacts-execution-state-and-projections)
- [9. Release units and states](#9-release-units-and-states)
  - [9.1 One-time genesis release](#91-one-time-genesis-release)
- [10. Release manifest and gate](#10-release-manifest-and-gate)
- [11. CI and release-path governance](#11-ci-and-release-path-governance)
- [12. Incident classes and response](#12-incident-classes-and-response)
- [13. Diagnosis, repair, and no-change records](#13-diagnosis-repair-and-no-change-records)
- [14. Required acceptance tests](#14-required-acceptance-tests)
- [15. Non-goals](#15-non-goals)

</details>

This is a stable future-policy design, not the current release plan. Implement
only the assurance or incident slice selected by a real claim; do not make the
whole framework a prerequisite for rapid scientific search. Current release
state and blockers are owned by [Status](../STATUS.md) and the
[Roadmap](ROADMAP.md).

Scope: exact verifiers, certificate checkers, Hamiltonian implementation
checkers, numerical evaluators, their release identities, production entry
paths, and correctness incidents

## 1. Purpose

Exact arithmetic and deterministic execution remove important sources of
ambiguity, but they do not make an implementation infallible. A deterministic
bug is still a reproducible bug. This policy defines how autoTQFT limits the
trusted computing base, supplies affirmative evidence for every promotion,
checks that production paths actually invoke the required gates, and responds
when a trusted component is found to be defective.

The policy applies to software and evaluation infrastructure. It does not
replace the mathematical semantics of a predicate, the scientific-evidence
policy, or the write protocol. Passing a software release gate means that a
particular implementation is admitted for a declared scope; it is not an
unqualified assertion that every possible implementation defect has been
excluded.

## 2. Authority is an evidence-bearing path

An authoritative result requires the complete admitted path:

```text
canonical subject and specification
+ released proposition, predicate, and mathematical-profile semantics
+ admitted engine or checker release
+ completed execution record
+ required raw outputs and certificates
+ complete statement-bound MethodAssuranceEvidence under a released profile
+ atomic claim publication and claim--run closure
= eligible scientific claim
```

Success at one layer does not imply success at a later layer:

```text
process exit zero
  != verifier completed its declared work
  != certificate was emitted and persisted
  != certificate passed the admitted checker
  != claim was atomically published
  != claim is admitted by a current view
```

Promotion requires affirmative evidence for every required condition. Missing,
empty, truncated, unparsable, stale, or identity-mismatched evidence MUST NOT be
interpreted as success. A gate for which completion cannot be established fails
closed and records the appropriate operational state.

## 3. Trusted computing base

Every exact-engine release MUST publish a `TrustedComputingBaseManifest` that
identifies the smallest set of components on which its claims depend. Depending
on the released scope, this normally includes:

- schema and canonical-byte parsers;
- exact scalar, field, embedding, and conjugation operations;
- tensor and diagram semantics;
- certificate grammar and certificate checker;
- atomic predicate implementations;
- profile composition and admission logic;
- claim--run closure and authoritative write checks;
- build/runtime components whose behavior can change a verdict; and
- the released dependency and execution environment.

Large search engines, LLMs, witness synthesizers, heuristic optimizers, and
candidate-ranking systems MUST remain outside the exact trusted computing
base. They may produce proposals and certificates, but an admitted checker must
validate the resulting evidence without trusting their internal success state.

For Hamiltonian and numerical paths, the trusted set is proposition-specific.
A compiler-conformance claim may depend on a canonical Hamiltonian parser,
finite-instance semantics, an independent operator oracle, comparison rules,
and scope matcher. A numerical evidence assessment additionally depends on its
registered extractors, analysis specifications, aggregation policy, and
evaluator identity; it never acquires the epistemic meaning of an exact proof.

## 4. Evaluation identity and acceptance records

Any component that can change admission, a benchmark score, or a scientific
summary MUST have the canonical versioned `EvaluationIdentity` owned by
[CORE_MODEL.md](CORE_MODEL.md). Its fields bind:

```text
evaluation_kind_and_version
evaluator_source_and_build_digest
verdict_dependency_closure_manifest_ref
parser_canonicalizer_and_registry_refs[]
fixture_input_and_policy_refs[]
threshold_tolerance_and_aggregation_refs[]
relevant_environment_and_backend_ref
required_output_contract_ref
```

The registry-attached content digest follows the excludes-self rule in the core
model; it is not another field in this policy.

The identity includes transitive verdict-changing components, not merely the
top-level executable name. Changing evaluator code, fixtures, parsers,
thresholds, tolerances, profile requirements, environment semantics, or a
verdict-changing dependency creates a new identity and a new evaluation. Old
results remain bound to the old identity.

The producer or optimizer being evaluated MUST NOT be able to modify its
admission evaluator, expected results, protected fixtures, aggregation policy,
or the code that interprets missing evidence. Shared libraries are permitted
only when they are explicitly included in both identities and the resulting
loss of independence is visible.

## 5. Assurance and independence levels

Verifier assurance is recorded by achieved evidence, not by an informal label:

1. **Internal replay:** the producing implementation rechecks its serialized
   result from persisted inputs.
2. **Separated certificate checking:** a smaller checker, independent of the
   search or synthesis algorithm, validates the certificate.
3. **Independent representation or implementation:** a distinct algorithm,
   representation, language, or exact backend performs a differential check.
4. **Formally checked kernel:** an admitted formal-kernel profile checks the
   complete in-scope theorem or refutation and its binding to the canonical
   scientific input. The named Lean 4 profile below is one explicitly selected
   formal route, not a requirement for every exact result.

An authoritative exact proof or refutation MUST reach at least level 2. Risky
canonicalization, exact-number, coherence, global-obstruction, and release
paths SHOULD be advanced to level 3.
A selected Lean-formal view requires its complete level-4 evidence. An adequate
exact result has no default formalization debt and MUST NOT be described as
Lean-checked or formal-kernel-checked without that evidence.

Assurance qualification and production candidate execution are distinct under
[ADR 0046](decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md).
One implementation becomes the canonical production verifier only after its
versioned semantic domain and transitive evaluation identity receive the
required package below. Ordinary candidates in that exact domain run the
qualified canonical verifier once. A level-3 differential is rerun per result
only when the selected claim profile requires independent result evidence;
otherwise it qualifies the implementation and is rerun when that
implementation or domain changes. A fresh same-implementation process replay
is lifecycle evidence, not a level-3 implementation differential.

Levels are derived descriptions of completed evidence, never claim fields or
unnamed permissions. The initial external level-2 route binds the concrete
`SeparatedExactCertificateCheckerProfile@v1`. A level-3 claim must instead bind
a separately qualified `IndependentExactCrossCheckProfile@v1` (or a released
successor with equivalent explicit requirements) whose evidence includes the
level-2 closure and the declared independent representation/implementation.
Neither external profile can issue Lean `MethodAssuranceEvidence`.

Separated certificate checking includes coverage, not only arithmetic on the
instances supplied by the producer. For a batch coherence or predicate claim,
the checker MUST derive the complete equation-instance manifest from the
canonical presentation and released predicate/profile versions, or verify an
independently produced coverage certificate whose enumerator is inside the
declared trusted boundary. The certificate binds the manifest digest, expected
and executed instance counts, and every residue/witness. A producer-controlled
list that silently omits a pentagon, hexagon, sector, basis index, or required
predicate cannot establish either a positive or negative profile claim.

Independence is assessed component by component. Two wrappers around the same
parser, canonicalizer, arithmetic library, or equation enumerator do not provide
full independent evidence for faults in the shared component.
Language, engine and process names are not assurance levels. Declare which
algorithms, representations and input/coverage checks are independent and
which remain shared. A separated certificate checker and an independent
verifier differential can discharge different obligations; one is not renamed
as the other. Existing stricter claim profiles retain their requirements.

### 5.1 Lean 4 formal-kernel profile

`Lean4FormalKernelProfile@v1` is the proposed named level-4 profile. Selecting it uses
a proof-carrying boundary: external programs may perform arbitrarily large
search, symbolic reconstruction, simplification, Groebner-basis computation,
enumeration, or proof planning, but they are certificate producers rather than
verdict authorities. Lean must either compute the decision within an admitted
proved-correct decision procedure or check a certificate whose soundness is
proved against the released mathematical predicate.

This is a TRUST-owned named profile instance of the CORE-owned shared
`MethodAssuranceProfile` envelope, not a mathematical `VerificationProfile`.
For example, `BasedRingProfile@v1` determines which mathematical predicates
must hold, while `Lean4FormalKernelProfile@v1` determines what evidence path may
claim that each predicate was proved or refuted. The two identities and their
versions are bound independently in the canonical `ScientificClaim` fields and
its CORE-envelope `MethodAssuranceEvidence`, whose profile-specific payloads
are TRUST-owned.

Every result admitted under this profile MUST bind and retain:

- a `CanonicalInputBridge` binding the exact canonical input bytes to their
  decoded Lean value, with a kernel-replayed round-trip or equivalent
  input-binding theorem;
- a `TrustedChallengeStatement` constructed independently of the submitted
  proof and compared with the checked declaration;
- the proposition, quantifier, subject/domain scope, predicate/profile
  versions, conventions, exact scalar domain, embedding, assumptions, and
  separate `EquationInstanceManifest` and
  `FormalObligationCoverageManifest` references;
- `FormalDeclarationEvidence` naming the fully qualified Lean declaration that
  establishes the exact positive or negative conclusion;
- a `FormalEnvironmentManifest` binding the Lean toolchain, formal-library
  lock, source tree, build configuration, generated proof/certificate inputs,
  and transitive dependency identities;
- an `AxiomDependencyClosureManifest` evaluated under a released allowlist and
  a reviewed `FormalSemanticCrosswalk`; and
- the kernel-check execution record, raw diagnostics admitted by privacy
  policy, artifacts, and canonical `MethodAssuranceEvidence`.

The later authoritative ledger write emits the WRITE-owned `CommitReceipt`
showing that claim--run--method-evidence closure passed. It is not a second
`MethodAssuranceEvidence` artifact and MUST NOT be substituted for the formal
assurance evidence.

The v1 profile MUST reject unfinished proofs, placeholder admissions,
undeclared domain-specific axioms, unsafe casts, foreign-code truth oracles, and
native/compiled decision shortcuts whose correctness is not replayed by the
admitted kernel proof. It need not demand a naive empty axiom list: any logical
or foundational axiom admitted by the profile is named, justified, versioned,
and visible in the recorded closure. Tactics and external solvers are allowed
only when their final contribution is a kernel-checked proof term or a
kernel-checked certificate derivation under that policy.

For v1, the denied axiom patterns include `sorryAx`, compiler-trust axioms, and
per-invocation native-decision axioms; an allowed foundational axiom must appear
in the explicit profile allowlist. Release-bearing proofs are built in an
isolated environment, checked by the ordinary Lean kernel, replayed with a
fresh proof rechecker, and compared against a trusted statement generated from
the canonical subject and proposition. Every claim entering this
Lean-formal view additionally replays the exported proof with at least one
admitted independent Lean proof checker. A proof that has only ordinary kernel
acceptance remains explicitly recorded through a distinct lower-assurance
method profile/evidence route or as a non-authoritative run; an incomplete
`Lean4FormalKernelProfile@v1` attempt cannot authorize a claim under that
profile. Tool names and versions are pinned in the release profile rather than
inferred from ambient installations. These controls follow Lean's
distinction between ordinary kernel acceptance, fresh replay, and gold-standard
statement comparison; see the official
[proof-validation guidance](https://lean-lang.org/doc/reference/latest/ValidatingProofs/).

A theorem about a generated Lean constant does not by itself establish a claim
about a stored candidate. The released input bridge must prove that the theorem
subject is the decode of the exact canonical artifact. Likewise, a formal proof
of profile membership does not automatically formalize every derived
topological datum: each datum or completeness assertion has its own proposition
and formal-coverage record.

Kernel acceptance proves the formal statement under its recorded definitions
and assumptions; it does not by itself prove that those definitions faithfully
encode the intended categorical or TQFT concept. Each released formal profile
therefore also requires a reviewed semantic crosswalk from every mathematical
obligation, convention, and applicability boundary to its Lean declarations,
plus source-bound positive, targeted-negative, boundary, and metamorphic
fixtures. The semantic review and reference evidence do not replace the kernel
proof, and the kernel proof does not replace that specification validation.

The generic data model may later admit another formal kernel under a distinct
profile and backend identity. It cannot report that result as
`Lean4FormalKernelProfile@v1`, and a policy successor cannot downgrade an
existing Lean-qualified view without an explicit constitutional review
[gate assignment (rule-evolution vs genesis) pending; see
docs/PROJECT_CONSTITUTION.md].

## 6. Verifying the verifier

Every admitted verifier or evaluator requires a versioned validation package
appropriate to its scope. It includes:

- independently sourced positive and negative fixtures;
- malformed, missing, truncated, and adversarial inputs;
- targeted counterexamples for each atomic predicate;
- property and metamorphic tests for relabeling, gauge, basis, field
  presentation, serialization, and other declared transformations;
- mutation tests demonstrating that scientifically meaningful checker defects
  are detected;
- differential implementations for critical paths where required;
- parser and certificate fuzzing;
- clean-environment and certificate-only replay;
- independent reconstruction or checked coverage of every required equation
  and predicate instance;
- known-defect regression artifacts; and
- explicit unsupported-feature and resource-failure cases.

A golden result MUST NOT be generated and accepted solely by the same path under
test. If independent mathematical review or an independent implementation is
not available, the missing assurance is recorded and the release scope is
narrowed accordingly.

## 7. Real production-path obligation

It is insufficient for a checker or policy to exist in the repository. Every
entry point is enumerated in a versioned `AuthoritativeEntryPointRegistry`:

```text
entry_point_id_and_version
kind                         # WRITE | IMPORT | MIGRATION | READ_VIEW |
                             # REPORT | EXPORT | DEPLOYMENT
implementation_and_runtime_ref
accepted_input_and_output_contracts[]
required_verification_admission_and_privacy_policy_refs[]
required_acceptance_purpose_and_gate_ids[]
downstream_store_or_surface_refs[]
```

Write, import, and migration paths execute the registered schema, verifier,
certificate, privacy, claim--run closure, and atomic publication obligations
applicable to the operation. Read, query, and report paths do not rerun a
checker; they resolve only admitted records and derived views at a declared
cutoff and expose validity, policy, and availability state. Export paths also
run the registered privacy/egress policy. Deployment paths prove that the
deployed revision and registry match the released manifest.

The obligation covers command-line tools, libraries, services, batch workers,
database imports, migration tools, administrative utilities, report builders,
and public APIs that are registered for authoritative use. Tests exercise each
registered configured entry point under its own required policy and verify that
invalid or incomplete evidence cannot cross that boundary and that any returned
or exported value resolves to the same persisted or derived canonical record.

Direct writes that bypass schema, privacy, claim--run closure, verifier,
certificate, or evidence gates are forbidden. Test-only enforcement or an
unused helper function does not satisfy this obligation. A missing runtime
binding, disabled gate, non-blocking required job, or fallback path is a release
blocking defect.

## 8. Raw artifacts, execution state, and projections

Raw scientific evidence, resumable execution state, and human-readable views
are different objects:

```text
immutable raw scientific artifact
!= resumable execution checkpoint
!= session or worker scratch state
!= log, summary, preview, or prompt projection
```

Privacy-admitted large exact residues, certificates, tensors, spectra, states,
traces, and numerical outputs are stored as artifacts. A log view or summary
cannot be the sole copy of admitted evidence. Evidence that cannot pass
information admission cannot support an authoritative claim merely to satisfy
retention. Every projection binds the source digest, projection method and
version, selected fields, and an omission summary. A decision that depends on
the complete source must restore complete coverage through retrieval,
streaming or an exhaustive chunk manifest, including across multiple LLM calls.

Cold restart, resume, retry, compaction, and provider reset MUST reconstruct
authority from durable typed records. A cached objective, prose summary,
process-local status, or stale checkpoint cannot supersede the ledger.
`TaskStateRecord`, `ExecutionCheckpoint`, and `TaskProtocolRegistry` follow the
shared envelope in [CORE_MODEL.md](CORE_MODEL.md); each phase declares its
completed and remaining obligations. Tests cover restart between every
registered publication phase, partial artifact upload, uncertain commit
response, stale scratch state, expired state, and incompatible checkpoint
versions. A checkpoint saves work but cannot satisfy an acceptance gate.

## 9. Release units and states

The project distinguishes at least five release or publication units:

1. semantic contract, schema, predicate, profile, or policy release;
2. verifier, compiler, extractor, evaluator, or other software release;
3. conformance, regression, evaluation, or numerical-corpus snapshot;
4. catalog or other derived-view publication; and
5. deployed API or service revision.

Passing one unit's gate does not imply the others. `tested`, `merged`,
`released`, `published`, `deployed`, and `live-smoke-checked` are separate
assertions.

A released unit is immutable. Append-only governance assessments may place it
in one of these operational states:

```text
ACTIVE_FOR_NEW_USE
QUARANTINED
REVOKED_FOR_NEW_USE
SUPERSEDED
```

Historical replay may still use a quarantined or superseded release when the
purpose is to reconstruct an old result. New authoritative claims follow the
current admission policy.

### 9.1 One-time genesis release

> Scope note (2026-07-20): this subsection is the deferred adversarial-bootstrap
> sketch (see RISK_REGISTER threat model). Genesis CONTENT semantics are owned
> by ADR 0014/0015, ADR 0016 D7 and ROADMAP I.h: the debug KB's evidence REPLAYS
> into the ledger at the human-gated genesis under frozen rules — a designed
> gate, not retroactive promotion.

The first release must include the ledger and the minimum semantics and
governance needed to interpret it. It therefore uses one explicit bootstrap
root instead of pretending that a prior authoritative ledger cutoff exists.
TRUST owns two canonical payloads and one canonical append-only approval
record; PRIVACY owns the referenced `GenesisAdmissionScopeManifest`:

```text
ReleaseCandidateBundle
  schema_id_and_version
  bundle_id
  exact_release_scope
    subject_refs[]
    release_purpose_ids[]
    governing_policy_refs[]
    structured_limitation_ids_and_refs[]
  release_scope_digest
  source_tree_build_and_dependency_refs[]
  candidate_schema_policy_and_registry_refs[]
  candidate_privacy_policy_and_genesis_scope_refs[]
  candidate_ledger_genesis_identity
  genesis_session_id
  evaluation_run_and_raw_evidence_refs[]
  T0_input_and_oracle_snapshot_refs[]
  pre_admission_privacy_scanner_risk_waiver_and_migration_evidence_refs[]
  member_digest_manifest

GenesisReleaseBasis
  schema_id_and_version
  basis_id
  release_candidate_bundle_ref
  candidate_ledger_genesis_identity
  allowed_release_purpose_ids[]
  project_and_ledger_identity
  genesis_approval_head_id
  required_approval_head_precondition  # ABSENT
  genesis_consumption_head_id
  required_consumption_precondition     # ABSENT
  allowed_consumer_role_id              # GENESIS_RELEASE_MANIFEST

GenesisApprovalRecord
  schema_id_and_version
  approval_record_id
  release_candidate_bundle_ref
  genesis_release_basis_ref
  acceptance_record_refs[]
  approved_release_scope_digest
  approved_candidate_ledger_prefix
    ledger_identity
    inclusive_cutoff
    last_ledger_commit_id
    ledger_chain_root
    mandatory_replay_evidence_manifest_ref_and_digest
  structured_limitation_ids_and_refs[]
  decision                              # APPROVE | REJECT
  approval_core_digest
  human_actor_role_and_endorsement_refs[]
  review_evidence_refs[]
  created_at
```

`bundle_id`, `basis_id`, and `approval_record_id` use their registered
domain-separated canonical identity rules and exclude their own identity field.
`release_scope_digest` covers only the complete `exact_release_scope`
substructure in registered order. The approval record must repeat that exact
digest; it cannot approve a prose paraphrase or an inferred superset.
`approval_core_digest` covers every substantive approval field, including the
exact candidate-ledger prefix and replay-evidence digest, while excluding the
record ID, itself, and endorsement refs. Each human endorsement signs that core
digest and its declared role. `approval_record_id` then covers the complete
record, including those endorsement refs, while excluding only itself.

`GenesisApprovalRecord` is the sole canonical human approval record for
genesis; no second `GovernanceEventRecord` is required to make the same
decision. It is a signed candidate-ledger record when appended and becomes the
authoritative approval event only when the final manifest/consumption predicate
succeeds. Later review, withdrawal, supersession, or incident consequences are
append-only governance events referencing this immutable record. A genesis
manifest binds this approval record; successor releases bind their ordinary
registered human approval events.

The candidate bundle closes only pre-admission candidate inputs and evidence.
It excludes the basis, all basis-bound ledger records, classifications and
privacy receipts, ledger frames and commit receipts, acceptance records,
approval record, and final release manifest, so their content digests do not
form a cycle. In particular, the bundle contains the candidate privacy policy
and admission-scope manifest but never the genesis receipts that reference the
bundle.

The required construction order is mechanical:

1. close the candidate bundle and its exact release-scope fields;
2. derive the single-use basis over that bundle;
3. use only the bundle-bound genesis privacy basis to commit the candidate
   ledger anchor, required governance/control records, and their receipts;
4. append the basis-bound release `AcceptanceRecord`s;
5. independently replay the entire candidate prefix, every privacy receipt,
   and every ledger frame, then append the admitted `GenesisApprovalRecord`
   while compare-and-swapping its basis-scoped approval head from `ABSENT` to
   that exact record;
6. construct a `ReleaseManifest` whose subjects, policies, ledger identity,
   release scope, limitations, and acceptance set are exactly closed by the
   bundle and approval; and
7. in the same final write as that manifest, compare-and-swap the named genesis
   consumption head from `ABSENT` to that exact manifest ref.

The final manifest refers to a preceding candidate-ledger cutoff at which its
approval inputs are visible; its own atomic ledger frame and `CommitReceipt`
bind the manifest publication and head transition. The bundle's
`release_scope_digest`, the approval's matching
`approved_release_scope_digest`, and a deterministic closure gate prohibit
the final manifest from adding an unreviewed subject, policy, purpose,
limitation, or ledger identity.

The final write's authority read set fixes both the approval head and the
current ledger head at the commit that appended the approved record. It also
binds that approval commit's frame and receipt. Any intervening prefix change,
new record, changed replay evidence, or different chain root invalidates the
read set and requires a successor bundle/basis rather than an expanded manifest.

Any required human quorum or role separation is resolved into the endorsement
refs before constructing the one immutable approval record. The final manifest
must bind the unique record selected by the basis-scoped approval head. A
competing approval or rejection loses the compare-and-swap. `REJECT` is terminal
for that bundle and basis; retry requires a successor bundle and new basis, so a
later write cannot shop among conflicting decisions or limitations.

`GenesisReleaseBasisRef` is permitted in `AcceptanceRecord.attempt_basis` only
for the one genesis release (ROADMAP I.h) that establishes this ledger and its minimum contract,
governance, storage, collection-input, and checker unit. It cannot accept a
`ScientificClaim`, publish a strict view, qualify a later release, initialize a
second ledger under the same project identity, or be reopened by waiver. The
candidate ledger prefix and every receipt are independently replayed before
approval. Multiple release acceptance records may reference the same basis, but
only one manifest can consume it: the consumption-head unique constraint and
compare-and-swap make concurrent alternatives conflict, and every loser fails
closed. On successful manifest publication the basis is permanently consumed;
all later acceptance uses an ordinary authority-qualified ledger cutoff. A
candidate cutoff before consumption cannot be substituted for such a basis.

Pre-release fixture runs remain candidate or quarantined evidence. The genesis
release publishes the reference input/oracle snapshot and the software and contracts,
not observed scientific claims or a future strict view. Fresh post-release runs
may create the first exact claims, but a conformance snapshot or strict view is
published only through its own ordinary-cutoff acceptance and collection/view
publication transaction. No earlier run is promoted retroactively.

## 10. Release manifest and gate

Each release publishes a machine-readable manifest containing, as applicable:

- manifest basis ledger cutoff and exact release subject refs;
- clean source revision and source-tree digest;
- schema, registry, profile, policy, and document digests;
- reproducible build identity, build-artifact digest, dependency lock, and
  software bill of materials;
- trusted-computing-base and evaluation identities;
- authoritative-entry-point registry digest and real-path acceptance evidence;
- conformance, mutation, differential, replay, storage, migration, and privacy
  evidence;
- exact collection snapshots and protected-evaluation exposure state;
- compatibility, migration, invalidation, and revalidation plan;
- known limitations and unsupported scope;
- exact `RiskControlRecord` refs for every in-scope open or controlled risk,
  including residual-risk expiry/revisit state;
- privacy waiver refs and their expiry state, where any bounded waiver was used;
- backup, rollback, and recovery prerequisites; and
- required human scientific and release approval event refs. [To be read as
  scoped to the constitutional gates (rule evolution; genesis); broader
  per-release human approvals are not a third gate.]

The canonical `ReleaseManifest` binds one or more complete
`AcceptanceRecord`s whose purpose is that exact release. The manifest does not
copy gate truth into an untracked boolean; live release eligibility is derived
from the immutable acceptance attempt and later validity, availability,
release-state, privacy, waiver, risk-control, approval, exposure, and policy
events at a declared cutoff. A reopened risk, expired waiver, withdrawn
approval, or unavailable required artifact can remove live eligibility without
rewriting the release attempt.

The manifest payload is upstream of its admission transaction. It therefore
excludes its own `InformationClassification`, `PrivacyAdmissionReceipt`,
`AdmittedWriteEnvelope`, `LedgerCommitFrame`, and `CommitReceipt`; those
downstream control records bind the exact manifest digest and publication/head
transition. A manifest cannot cite its own receipt as an input or form a
manifest--admission content cycle.

Only the one genesis manifest may bind acceptance records whose basis is a
`GenesisReleaseBasisRef`; it also binds the consumed basis and
`GenesisApprovalRecord`. Every successor manifest requires ordinary
ledger-cutoff bases. The genesis exception changes no scientific-claim or
strict-view admission rule.

An absent required job, artifact, signature, or explicit `PASS` result blocks
release. Truthiness, a missing anti-cheating result, an empty parser output, or a
job skipped because infrastructure was unavailable MUST NOT be interpreted as
passing.

## 11. CI and release-path governance

The required validation lanes include, as applicable:

- schema, link, formatting, lint, and type checks;
- exact positive, negative, boundary, and metamorphic conformance;
- mutation, fuzz, property, and differential tests;
- certificate-only and clean-environment replay;
- canonicalization cross-implementation checks;
- atomicity, concurrency, crash, migration, and restore tests;
- Hamiltonian compiler and independent finite-system conformance;
- numerical reproducibility, convergence, extractor, and evidence challenges;
- evaluator isolation, exposure, and anti-cheating checks;
- secret and privacy/operational-metadata gates;
- clean-clone reconstruction and release-manifest verification; and
- deployed API/database/report parity smoke tests.

Required lanes are blocking. Their names, triggers, protected status, and
requiredness are themselves tested or reviewed so a change cannot silently
remove, narrow, or make a scientific gate non-blocking. Local validation and CI
MUST share the same versioned semantics even when execution environments differ.
Repository-level checks follow the current lightweight policy in
[REPOSITORY_GOVERNANCE.md](REPOSITORY_GOVERNANCE.md). A Git commit, successful
push, matching remote object, or CI pass remains engineering evidence; none is
itself a verifier release, scientific `AcceptanceRecord`, or accepted claim.

## 12. Incident classes and response

Correctness and trust incidents include:

- verifier, certificate-checker, canonicalization, or exact-arithmetic defect;
- claim--run closure or publication-path bypass;
- ledger, artifact, backup, or dependency corruption;
- benchmark exposure, evaluator modification, or mismatch between an
  `EvaluationIdentity` and its `AcceptanceRecord`;
- Hamiltonian specification, compiler, sector, or boundary mismatch;
- numerical solver, extractor, analysis, aggregation, or calibration defect;
- privacy, credential, sandbox, or restricted-information failure; and
- resume, migration, environment, or provider drift that changes authority.

All classes use the shared `IncidentRecord` envelope in
[CORE_MODEL.md](CORE_MODEL.md). For privacy or credential incidents,
[PRIVACY_AND_INFORMATION_POLICY.md](PRIVACY_AND_INFORMATION_POLICY.md) owns
disclosure containment, rotation, notification, copy/history remediation, and
restricted forensic handling. This policy owns scientific dependency impact,
release quarantine, evidence-validity changes, replay/revalidation, and return
to authoritative service. Both procedures append to the same incident identity
rather than creating competing incident histories.

The response is:

```text
detect and preserve safe evidence
-> classify severity and assign an owner
-> freeze the affected publication path
-> identify the exact defective release or identity
-> compute the dependency blast radius
-> mark affected evidence UNDER_REVIEW
-> repair through a successor release
-> replay and revalidate
-> publish successor views and scoped status
-> add regression, risk update, and reviewed closure
```

Historical asserted outcomes are not edited. Evidence becomes `INVALIDATED`
only after an impact assessment establishes that its path is unsound. Unaffected
claims remain admitted when their dependency closure proves independence from
the defect.

## 13. Diagnosis, repair, and no-change records

Operational observations, `DiagnosticHypothesis`, `RepairProposal`, and
`NoChangeAssessment` are distinct immutable payload artifacts. Governance
events record support, retraction, execution, verification, and supersession;
they do not mutate those payloads. A plausible diagnosis does not become fact
because it motivated a patch.

A justified no-change result is useful evidence when a reviewed investigation
shows that the inspected component is not responsible or that the proposed
change would violate the contract. It records the investigated scope, evidence,
remaining hypotheses, and what new evidence would justify repeating the work.
It is not a scientific refutation and is not silently classified as task
failure.

Framework progress and scientific progress are reported separately. New code,
tests, schemas, orchestration, or dashboards do not by themselves establish a
new verified TQFT, obstruction, topological datum, or lattice-realization claim.

## 14. Required acceptance tests

Before this policy can govern authoritative publication, tests MUST show that:

- a zero-exit verifier without its required certificate cannot publish a claim;
- missing, empty, stale, or wrong-identity evaluator evidence fails closed;
- changing a verdict-affecting dependency changes `EvaluationIdentity`;
- a proposer cannot modify or read protected evaluator inputs or acceptance
  logic outside its declared capability;
- every production entry point invokes the exact required path and policy bound
  to its registry entry, including read-only view resolution for read/report
  paths and full write admission for publication paths;
- a direct database or migration bypass is rejected;
- corrupted certificates, residues, scopes, dependencies, and subject digests
  are detected;
- privacy-admitted raw evidence remains available when logs and projections are
  truncated, while a governed deletion test produces a tombstone and removes
  live replay eligibility;
- cold restart and resume do not recover authority from stale scratch state;
- a checker defect identifies all and only dependency-reachable claims for
  review; and
- a historical replay reads its declared frozen implementation checkout and
  rejects a different current checkout, rather than silently substituting
  successor source bytes; and
- old releases and snapshots remain historically replayable after a successor
  is published when their admitted evidence remains available; otherwise their
  identity, tombstone, asserted history, and loss-of-replay impact remain
  reconstructable.

## 15. Non-goals

This policy does not require one programming language, database, CI provider,
packaging system, or deployment platform, nor does it prevent additional proof
assistants from supplying independent evidence. Lean 4 is required only for
the specifically named Lean-formal profile, not as the destination of every
research result. It does not claim that finite testing proves a
verifier free of all defects. It establishes a small, explicit,
evidence-bearing and revisable trust path so that stronger assurance can be
added without changing the meaning or history of scientific claims.
