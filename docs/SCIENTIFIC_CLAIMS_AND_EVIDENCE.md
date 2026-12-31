# Scientific Claims and Evidence Policy

**Audience:** theorists, verifier authors and lattice-evidence contributors
**Status:** draft scientific-policy candidate; not a released contract
**Purpose:** explore how claims, evidence, uncertainty and refutation remain distinct

Scope: categorical and typed-TQFT claims, Hamiltonian implementation, and
lattice-realization evidence

<details>
<summary><strong>Contents</strong></summary>

- [1. Purpose](#1-purpose)
- [2. Epistemic layers](#2-epistemic-layers)
- [3. The proposition is the unit of verification](#3-the-proposition-is-the-unit-of-verification)
  - [3.1 Quantifier scope is mandatory](#31-quantifier-scope-is-mandatory)
  - [3.2 Absence is not a negative result](#32-absence-is-not-a-negative-result)
  - [3.3 Scientific type is part of the proposition](#33-scientific-type-is-part-of-the-proposition)
  - [3.4 Verifier qualification is not candidate evidence](#34-verifier-qualification-is-not-candidate-evidence)
- [4. Orthogonal status axes](#4-orthogonal-status-axes)
  - [4.1 Exact scientific outcome](#41-exact-scientific-outcome)
  - [4.2 Run status](#42-run-status)
  - [4.3 Applicability](#43-applicability)
  - [4.4 Claim lifecycle](#44-claim-lifecycle)
  - [4.5 Evidence validity](#45-evidence-validity)
  - [4.6 Evidence availability](#46-evidence-availability)
  - [4.7 Current-policy coverage](#47-current-policy-coverage)
  - [4.8 Agreement](#48-agreement)
  - [4.9 Revalidation job](#49-revalidation-job)
- [5. Verification profiles form a versioned DAG](#5-verification-profiles-form-a-versioned-dag)
  - [5.1 Atomic predicates and aggregate membership](#51-atomic-predicates-and-aggregate-membership)
  - [5.2 Verification frontier](#52-verification-frontier)
- [6. Exact proof and exact refutation](#6-exact-proof-and-exact-refutation)
  - [6.1 Exactness policy](#61-exactness-policy)
  - [6.2 Proof certificates](#62-proof-certificates)
  - [6.3 Refutation certificates](#63-refutation-certificates)
  - [6.4 Generic checkers, not candidate-specific code](#64-generic-checkers-not-candidate-specific-code)
- [7. Derived topological data are claims too](#7-derived-topological-data-are-claims-too)
- [8. Human and language-model boundaries](#8-human-and-language-model-boundaries)
  - [8.1 Machine claims are immutable](#81-machine-claims-are-immutable)
  - [8.2 Human contributions](#82-human-contributions)
  - [8.3 Language-model contributions](#83-language-model-contributions)
- [9. Hamiltonian specification and implementation claims](#9-hamiltonian-specification-and-implementation-claims)
  - [9.1 Separate implementation propositions](#91-separate-implementation-propositions)
  - [9.2 What implementation conformance does not imply](#92-what-implementation-conformance-does-not-imply)
- [10. Numerical lattice evidence is not exact verification](#10-numerical-lattice-evidence-is-not-exact-verification)
  - [10.1 Realization proposition vocabulary](#101-realization-proposition-vocabulary)
  - [10.2 Reproducibility and determinism](#102-reproducibility-and-determinism)
  - [10.3 Observable matching contract](#103-observable-matching-contract)
  - [10.4 Analysis multiverse](#104-analysis-multiverse)
  - [10.5 Competing hypotheses and open-world inference](#105-competing-hypotheses-and-open-world-inference)
  - [10.6 Numerical evidence axes and summaries](#106-numerical-evidence-axes-and-summaries)
  - [10.7 Abstention is required behavior](#107-abstention-is-required-behavior)
- [11. Human interpretation of numerical evidence](#11-human-interpretation-of-numerical-evidence)
- [12. Dynamic datasets and claim stability](#12-dynamic-datasets-and-claim-stability)
- [13. Aggregation and human-readable presentation](#13-aggregation-and-human-readable-presentation)
- [14. Required system invariants](#14-required-system-invariants)
- [15. Illustrative examples](#15-illustrative-examples)
  - [15.1 A supplied associator fails](#151-a-supplied-associator-fails)
  - [15.2 A category fails a unitary target profile](#152-a-category-fails-a-unitary-target-profile)
  - [15.3 A lattice candidate matches partial topological data](#153-a-lattice-candidate-matches-partial-topological-data)
  - [15.4 Finite-size conclusions depend on the fit](#154-finite-size-conclusions-depend-on-the-fit)
- [16. Policy extension rule](#16-policy-extension-rule)

</details>

## 1. Purpose

This policy distinguishes what evidence supports each scientific claim and how
uncertainty, refutation, disagreement and incomplete work must remain visible.
Its generic record names refer to the [candidate core model](CORE_MODEL.md),
not a running registry or a first-research-release implementation checklist.
Current category research uses the [existing stage owners](ARCHITECTURE.md#one-complete-category-through-the-actual-owners):
complete supplied/constructed data, exact proof, optional scoped identity and
retained evidence. Do not add parallel claim/run/approval records around that
chain merely to instantiate this draft vocabulary. A separately selected
product contract may adopt the necessary mappings under its own scope.

The central rule is:

> The system records scoped propositions and evidence. It does not assign an unqualified binary label such as `verified = true` to a theory or lattice model.

Exact mathematical consistency and lattice-realization evidence have different epistemic standards:

- Categorical consistency and typed-TQFT construction are exact mathematical
  questions once the scientific type, proposition, mathematical
  `VerificationProfile`, and separate method-assurance route are specified.
- A lattice realization inferred from finite numerical data is an evidence assessment, not a general mathematical proof of the thermodynamic phase.
- Correct implementation of a Hamiltonian is a separate claim from both of the above.

The database MUST preserve these distinctions. A user-facing summary MAY be concise, but it MUST be derivable from the underlying claims and MUST link back to their scope, evidence, and provenance.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY**
describe design intent in this draft. They are binding only where a committed
validator, hook or gate enforces them; versioned schema releases occur through
the rule-evolution gate.

## 2. Epistemic layers

The project separates at least the following layers:

1. **Proposal**: a candidate fusion rule, categorical presentation, Hamiltonian, analysis plan, or interpretation.
2. **Exact specification**: a machine-readable proposition with explicit assumptions, domains, and quantifiers.
3. **Computation**: exact checking, symbolic derivation, simulation, observable extraction, or statistical analysis.
4. **Evidence**: a replayable certificate, counterexample, raw numerical artifact, or analysis result.
5. **Scientific claim**: a scoped assertion supported, contradicted, proved, disproved, or left unresolved by that evidence.
6. **Review**: human or automated assessment of the claim and its evidence.
7. **View**: a policy-derived summary for a catalog, query, benchmark, or human-readable page.

No transition between these layers is implicit. In particular:

- a proposal is not evidence;
- a successful program run is not automatically a scientific proof;
- failure to find a witness is not a proof of nonexistence;
- numerical compatibility is not exact verification;
- review or catalog membership does not change the mathematical outcome of a machine claim.

## 3. The proposition is the unit of verification

Every machine-specified claim MUST identify the exact proposition being
evaluated. The proposed `ScientificClaim` envelope in
[CORE_MODEL.md](CORE_MODEL.md#2-canonical-claim-envelope) expresses these
distinctions for a future shared product contract; current research uses its
actual receipt/result contracts, not an additional envelope. The proposed fields encode the subject, versioned
proposition and parameters, subject/domain scope, logical quantifier,
assumptions, outcome scheme and payload, method, evidence, dependencies,
producer, and provenance. Reviews, disputes, lifecycle, evidence-validity,
evidence-availability, and current-policy-coverage records are
linked append-only records, not mutable fields inside the claim.

The proposition and outcome-scheme definitions MUST be versioned. The
`asserted_outcome` carries the registered scheme and its `value_or_axes`: exact
claims use the exact scientific outcome scheme, while numerical claims use the
registered numerical evidence axes. The subject MUST refer to an immutable
presentation or version, not merely to a mutable display name. The canonical
envelope and vocabularies are maintained in [CORE_MODEL.md](CORE_MODEL.md).

### 3.1 Quantifier scope is mandatory

Negative results are especially dangerous when their quantifiers are omitted. For example, if a supplied associator fails a pentagon equation, the checker has established

```math
\neg P(N,F_{\mathrm{given}}),
```

not

```math
\neg\exists F\;P(N,F).
```

Likewise:

- refuting one supplied braiding does not prove that the fusion category admits no braiding;
- showing one braiding to be degenerate does not prove that every braiding is degenerate;
- failing a unitary profile does not imply failure of a nonunitary profile;
- finding no solution within a bounded search does not prove global nonexistence outside that bound;
- numerically disfavoring one Hamiltonian parameter point does not rule out the Hamiltonian family or all lattice realizations of the TQFT.

Every claim MUST therefore state a subject/domain scope, a separate logical
quantifier, and the registered proposition kind. Initial domain-scope examples
include:

```text
CONCRETE_PRESENTATION
DECLARED_COMPLETION_PROBLEM
ENUMERATED_PRESENTATION_DOMAIN
BOUNDED_PARAMETER_REGION
FINITE_NUMERICAL_DATASET
```

The quantifier is independently `GROUND`, `EXISTS`, or `FOR_ALL` and binds its
variables and exact domains. For example, membership of one supplied object in
`FusionCategoryProfile@v1` is a `GROUND` profile-membership proposition with
`CONCRETE_PRESENTATION` scope; a no-completion conclusion is `DISPROVED` applied
to an `EXISTS` claim over a `DECLARED_COMPLETION_PROBLEM`. The scope MUST include relevant
bounds, domains, equivalence conventions, assumptions, and exclusions. A
downstream system MUST NOT strengthen the quantifier or domain of an upstream
claim.

The canonical `quantifier_spec` is the only logical quantifier. Proposition IDs
name unquantified predicate schemas, and a `CompletionProblemSpec` supplies
variables, domains, bounds, and constraints without repeating `EXISTS` or
`FOR_ALL`. Claim admission rejects proposition names or parameters whose
registered semantics duplicate or conflict with the canonical quantifier.
A deterministic finite conjunction over the fully enumerated members of one
immutable subject is instead a registered `GROUND` predicate; profile
membership and manifest coverage use this rule only when member coverage is
itself checked.

### 3.2 Absence is not a negative result

The absence of a proof, certificate, run, database record, or known construction MUST NOT be interpreted as evidence of falsehood. The following are all distinct:

- not attempted;
- required input missing;
- unsupported by the current engine;
- resource-limited;
- attempted but unresolved;
- exactly disproved within a stated scope.

### 3.3 Scientific type is part of the proposition

Categorical and field-theoretic claims are never interchangeable. A
`CategoricalPresentation` may satisfy a based-ring, fusion, braided, ribbon, or
modular profile. A separate registered construction with checked premises is
required to produce a dimension-, tangential-structure-, and anomaly-bearing
`TQFTPresentation`. Lattice evidence targets the latter through a
`RealizationTargetSpec`. `TypedTQFTConstructionProfile@v1` evaluates static
exact construction-readiness without becoming the construction proof. A
backend-specific `LatticeRealizationAdmissionProfile` evaluates current claim
eligibility, target, data-coverage, applicability, and operational gates and
emits an `AcceptanceRecord`; neither its passage nor the static profile claim
is a lattice-realization claim. The candidate design contracts are in
[THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md).
Only their mechanically enforced, versioned schema surfaces own released
semantics.

### 3.4 Verifier qualification is not candidate evidence

The permanent trust boundary is between an untrusted proposer and the exact
verifier that decides its frozen proposition. A second verifier
implementation, certificate checker, or formal path has a separate role: it
qualifies an implementation/domain or supplies the additional evidence
required by a selected result profile. These claims must not be conflated.

Under
[ADR 0046](decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md),
an ordinary in-domain candidate is checked once by the activated qualified
canonical verifier. The candidate records only evidence actually executed for
that candidate; it cannot inherit an E3/E4 label from the verifier's
qualification campaign. If its own profile requires independent or formal
evidence, that route executes and binds the exact candidate before the result
can reach that rung. Fresh replay of the same algorithm may close archive or
lifecycle claims, but does not become a distinct implementation claim.

Set completeness, solution-family exhaustion, equivalence, novelty, and
record/product admission remain independent propositions. Qualifying a
single-object verifier neither proves nor bypasses them.

## 4. Orthogonal status axes

A single status field cannot faithfully represent scientific outcome, execution
state, applicability, evidence validity, current-policy coverage, and
disagreement. The project therefore uses separate axes.

CORE owns the proposed [outcome vocabulary](CORE_MODEL.md#22-outcome-schemes)
and [operational/view axes](CORE_MODEL.md#3-orthogonal-operational-and-view-axes).
The distinctions below are scientific meanings, not duplicate enum definitions
or an implemented CORE registry. Current consumers use their actual declared
schemas and typed outcomes; a draft vocabulary does not authorize renaming
stored results or adding wrappers.

### 4.1 Exact scientific outcome

`PROVED` and `DISPROVED` require accepted evidence for the exact proposition;
`UNRESOLVED` establishes neither and is not a weak negative. A completed
existential method may remain unresolved. Operational failure supplies no
mathematical refutation, irrespective of its owning receipt's status spelling.

### 4.2 Run status

Execution state describes completion, invalid/incomplete input, unsupported
capability, resource limits, errors or cancellation. Absence of a run is not a
completed attempt. A completed, valid proof stage establishes its scoped result;
a later identity or assembly failure does not erase that proof. Human arguments
and literature assertions retain their own epistemic class until an admitted
exact check supplies machine evidence.

### 4.3 Applicability

Applicability is separate from truth and execution. For example, bosonic
modularity may be inapplicable to an input specified only as a fusion category.
An unassessed applicability condition cannot be silently treated as satisfied.

### 4.4 Claim lifecycle

Supersession or retraction changes a claim's current use, not what the
historical run asserted. Preserve the original assertion and the reason for
the changed status; do not edit its outcome in place.

### 4.5 Evidence validity

A relevant checker bug, corrupted input or retracted dependency can invalidate
the evidence path without rewriting the historical outcome. A policy/profile
update alone does not invalidate evidence for an older scoped claim.

### 4.6 Evidence availability

Availability is assessed at a declared cutoff and access context. Restricted
evidence may remain replayable by authorized roles. Governed deletion or
missing/corrupt bytes remove live replay eligibility without deciding
mathematical truth or rewriting the historical outcome.

### 4.7 Current-policy coverage

This states whether a claim has been evaluated under the policy/profile,
catalogue or hypothesis snapshot selected by a current view. It is not a truth
value; an older claim remains interpretable under its recorded scope.

### 4.8 Agreement

Conflict is a relation among claims, not an atomic checker verdict. Conflicting
claims coexist until resolved. A view must expose its selection policy rather
than silently display only a preferred result.

### 4.9 Revalidation job

Requested, queued, running, completed, failed or cancelled revalidation is
operational state. Failure does not change the old claim or refute its subject;
a successful revalidation retains its own actual run and evidence. A source
refactor alone does not require such a job.

## 5. Verification profiles form a versioned DAG

There is no universal scalar "verification level." Different mathematical structures branch, and one object may satisfy several profiles simultaneously.

A verification profile states its mathematical structure, required inputs,
applicability, predicates, aggregation and nonacceptance meanings. CORE owns
the proposed shared envelope; this policy interprets those responsibilities
without repeating its fields or requiring a second schema in current research.

The aggregation rule and allowed evidence semantics are mathematical and
backend-neutral. Concrete certificate formats, proof-assistant identity,
replay requirements, trusted dependencies, and assurance thresholds are bound
through the separate CORE-owned shared `MethodAssuranceProfile` and
`MethodAssuranceEvidence` envelopes and the TRUST-owned named profile instances
and assurance payload policies.

The single proposed initial prerequisite graph is maintained in
[CORE_MODEL.md](CORE_MODEL.md); once released, that version is the normative
graph for claims that bind it. Upon release, this policy fixes how that graph is
interpreted:
actual prerequisites are registered edges; unitarity, pivotality, sphericality,
braiding, ribbon structure, nondegeneracy, and the transparent sector remain
separate predicates; and profiles may have multiple parents. A center is a
certified construction relation whose output undergoes its own checks, not a
subtype edge. Super-modular data may eventually participate in a specifically
named spin-TQFT construction, but v1 publishes no such proved profile until the
extension/shadow, spin-tangential, invertible-sector, and anomaly contracts are
registered. This is not a universal classification of spin TQFTs. New theory
classes MUST be added by new profiles and predicates rather than by weakening
existing meanings.

### 5.1 Atomic predicates and aggregate membership

Profiles aggregate atomic propositions such as:

- fusion coefficients satisfy integrality, unit, duality, and associativity requirements;
- supplied unit and associator data satisfy triangle and pentagon equations;
- evaluation and coevaluation data satisfy rigidity identities;
- pivotal or spherical data satisfy the declared coherence conditions;
- supplied braiding data satisfy hexagon equations;
- ribbon and balancing identities hold;
- exact unitarity and positivity conditions hold under the specified complex embedding;
- the Müger center has the structure required by the target profile;
- additional tangential-structure or invertible-sector data satisfy their registered conditions.

Profile membership for a concrete presentation may be `PROVED` only when every
required predicate is proved under the mathematical profile's registered
predicate-aggregation rule. A disproved required predicate disproves membership
of that presentation in that profile. It does not automatically disprove the
existence of a different completion or presentation.

### 5.2 Verification frontier

Human-readable pages MAY show a **verification frontier**: the set of maximal profiles currently proved for a subject, together with relevant disproved and unresolved propositions. The frontier is derived from the profile DAG and claims; it is not a manually editable level.

For example:

```text
PROVED:      SphericalFusionCategoryProfile@v1
PROVED:      UnitaryFusionCategoryProfile@v1
DISPROVED:   SUPPLIED_R_SATISFIES_HEXAGON@v1
UNRESOLVED:  MODULAR_BRAIDING_SATISFIES_PROFILE@v1
             quantifier=EXISTS over CompletionProblemSpec B@v1
```

This is more informative than either `partially verified` or `verification level = 3`.
The mathematical frontier is not an assurance summary. Each displayed frontier
claim MUST also expose its separately bound method-assurance profile, evidence,
and derived achieved assurance; claims with the same mathematical proposition
but external level-2, external level-3, and Lean-formal routes remain separate.

## 6. Exact proof and exact refutation

### 6.1 Exactness policy

Exact TQFT-consistency claims MUST use exact representations and exact
predicates. Floating-point tolerances MUST NOT establish algebraic equality,
unitarity, nondegeneracy, positivity, or a coherence identity.

The exact representation MUST identify enough structure to make the claim unambiguous, including as applicable:

- an exact number field or exact symbolic domain;
- a chosen embedding into the complex numbers;
- exact complex conjugation;
- isolating data for algebraic roots;
- bases for all fusion spaces;
- gauge and normalization conventions;
- all structure maps required by the target profile.

Approximate arithmetic MAY be used to discover or reconstruct an exact candidate. The full proposition MUST then be checked again using the exact artifact.

### 6.2 Proof certificates

Accepted proof evidence may include:

- an exact witness whose defining equations are replayed by a generic checker;
- a formally checked derivation;
- a theorem-application certificate that includes machine-checkable premises;
- a complete enumeration certificate for a finite domain;
- a composition of already accepted claims under a registered inference rule.

A certificate-producing symbolic solver is not automatically part of the
trusted decision path. Every authoritative exact proof MUST be accepted by a
checker separated from the search or synthesis algorithm. The bound
`MethodAssuranceProfile` may additionally require an independent
representation, implementation, or formally checked kernel. The accepted
conclusion is always relative to the mathematical `VerificationProfile`,
proposition and predicate registry, method-assurance profile, checker and
evaluation identity, exact arithmetic implementation, and recorded assumptions.

The path requires affirmative evidence: a zero exit code, a solver's `SAT`
message, an empty error list, or a missing certificate-check result is not proof.
Certificate bytes, checker output, coverage, and the completed execution record
must be persisted and bound before a claim can be admitted.

For a batch predicate, the checker derives the complete required domain from
the exact subject and qualified predicate definitions, or checks sufficient
coverage evidence. It cannot trust the proposer's equation list or a matching
count alone. Streaming, block structure and qualified mathematical reductions
may discharge the full proposition without materializing or hashing every
equation instance. A sufficient reduction checks all its premises and records
the actual proof route and coverage; it must not pretend that omitted direct
equations were executed. See the [complete matrix proof boundary](design/multiplicity.md#complete-splitting-basis-certificates).
A failed supplied reduction witness alone is not a refutation of the category.

### 6.3 Refutation certificates

Refutation is a first-class scientific result. Accepted refutation evidence may include:

1. **Concrete counterexample certificate**: indices and an exact nonzero residue for a required equation. This refutes a supplied presentation or predicate instance.
2. **Obstruction certificate**: a registered no-go theorem plus exactly proved premises, such as a categorifiability, anomaly, indicator, or formal-codegree obstruction.
3. **No-completion certificate**: a proof that no missing data can complete the
   declared candidate in the quantified domain, for example an exact algebraic
   unsatisfiability certificate bound to a `CompletionProblemSpec`.
4. **Exhaustive bounded-search certificate**: proof that all candidates in an explicitly finite domain were enumerated and rejected.
5. **Exact invariant mismatch**: a mismatch that logically contradicts the declared proposition under registered assumptions.

The certificate MUST state whether it excludes:

- one concrete tensor presentation;
- one gauge or relabeling equivalence class;
- every completion of a partial object under declared constraints;
- a theory profile for a fixed entity;
- an entire finite search domain.

`solver returned no solution`, `timeout`, and `no witness found` are not refutation certificates.

Every global no-completion claim MUST bind the coefficient/domain semantics,
equations and inequations, saturation and invertibility constraints,
conjugation/positivity conditions, gauge fixing and orbit-coverage proof, ansatz
scope, bounds, and certificate checker required by
[THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md).
Unsatisfiability of an uncovered gauge-fixed ansatz is not a global obstruction.
An authoritative refutation certificate is subject to the same separated
checker and identity requirements as a proof certificate.

### 6.4 Generic checkers, not candidate-specific code

Authoritative machine-exact verdicts MUST be produced by versioned generic
engines operating on declared artifacts. Candidate-specific code written ad hoc
by a human or language model MUST NOT directly produce a publishable exact
verdict.

New trusted-checker code needs its mathematical specification, applicable
qualification, adverse controls and reviewed adoption before canonical use.
Ordinary untrusted proposal/method revision is not such an adoption. Source
origin neither grants nor removes trust, and a source refactor alone does not
require a new scientific record format or reminted completed results.

An unsupported mathematical primitive MUST yield `UNSUPPORTED`. The system MUST NOT silently generate a special checker and continue at the same trust level.

## 7. Derived topological data are claims too

Topological data computed from a presentation satisfying a declared exact
profile are not unversioned facts. Each `TopologicalData` artifact plus its
`STRUCTURED_VALUE_ASSERTION` claim MUST identify:

- the exact source presentation and claims on which it depends;
- the derivation algorithm and version;
- conventions and normalization;
- exact output when the datum is exact;
- any equivalence freedoms, such as anyon relabeling or projective phase;
- the registered datum type, prerequisite profile, allowed consumers, and
  ambiguity group.

Evidence-validity and current-policy-coverage assessments are linked records on
the structured-value claim; they are not mutable fields inside the datum.
For a run-produced datum, its digest MUST be the claim's
`object_refs_or_exact_value`, the claim MUST reference the producing
`ExecutionRunRecord`, and that record MUST list the digest as an output. A datum
and an unrelated completed run cannot be paired by ingestion.

Examples include object Frobenius--Perron dimensions, separate left and right
pivotal dimensions, spherical object and global dimensions, unitary object
quantum dimensions and $`\mathcal D`$, unnormalized categorical $S$, normalized modular
$`\mathcal S`$, topological twists, framed/projective $T$, a multiplicative
central-charge phase or declared real lift, Frobenius--Schur indicators,
mapping-class-group representations, link or manifold invariants, condensable
algebras, and boundary data. Each name denotes a registered datum type rather
than an interchangeable display label.

If an upstream claim is retracted or its evidence is invalidated, dependent
data MUST be discoverable by dependency traversal and MUST NOT remain silently
presented as current strict results. A policy-only change may require
re-evaluation for a newly selected claim or view; it does not invalidate or
automatically rerun the historical scoped claim.

Claims that “all relevant data were generated” MUST bind a versioned
`TopologicalDataRequest` and `TopologicalDataManifest`. The system separately
proves that every request item is accounted for and, when true, that all required
items have admitted evidence-valid structured-value claims. Missing,
inapplicable, unsupported, or resource-limited entries remain explicit and are
not converted into refutations.

## 8. Human and language-model boundaries

### 8.1 Machine claims are immutable

A machine-produced claim and its `ExecutionRunRecord` MUST NOT be edited in place. A new
run may supersede it; a reviewer may dispute it; a relevant bug report may put
its evidence under review or invalidate it; but the historical artifact remains
auditable as an immutable record.

### 8.2 Human contributions

Humans MAY add:

- a scoped mathematical proof or refutation;
- a literature-backed assertion;
- an independent review or endorsement;
- a dispute, suspected bug, or request for revalidation;
- an equivalence proposal;
- a curation, benchmark, or workflow decision.

Human contributions MUST be separate claims or review records with author, scope, rationale, evidence, time, and review state. A manual label MUST NOT overwrite `PROVED` or `DISPROVED` from a machine run, and catalog curation MUST NOT imply mathematical verification.

Illustrative method families (not a second epistemic-class enum) include:

```text
EXACT_CERTIFICATE_CHECKER
FORMAL_PROOF_ASSISTANT_KERNEL
LEAN4_KERNEL_CHECKER
HUMAN_ARGUMENT_SUBMISSION
LITERATURE_IMPORT_PIPELINE
NUMERICAL_ANALYSIS_PIPELINE
```

The generic formal method family MUST name its concrete backend profile. The
proposed Lean-specific instance is `Lean4FormalKernelProfile@v1`. Its method
assurance evidence means that the canonical subject binding and the scoped
theorem or refutation were checked by the admitted Lean 4 kernel and completed
every fresh, trusted-statement, and independent replay required by that profile;
it does not merely mean that Lean appeared somewhere in a pipeline. An external
symbolic package may be recorded as a certificate producer or independent exact
checker, but its success status cannot supply this `MethodAssuranceEvidence`.
An adequate exact certificate can instead establish the selected exact claim;
it is not an incomplete Lean proof or an instruction to begin formalization.

Review labels such as `HUMAN_ENDORSED`, `DISPUTED`, and `NEEDS_RECHECK` describe review, not truth.

### 8.3 Language-model contributions

Language models may supply complete data, formulas/programs, structured ansatze,
mathematical reductions and untrusted experimental methods. Every category
still crosses the ordinary complete exact acceptance path; experimental code
cannot change trusted acceptance or completed DBs. Useful partial research and
typed failures are retained at their own scope. Model absence or failure has no
negative-category or coverage meaning. Permanent specialized proposal remains
an empirical choice under the [research policy](design/agentic-theory-control-and-proposal-experiments.md),
not a mandatory agent/memory architecture.

A language model MAY propose candidates, proof strategies, analysis specifications, competing hypotheses, annotations, or code changes. Such outputs MUST be marked with provenance such as `LLM_PROPOSED` and treated as untrusted until processed through the appropriate exact, software, numerical, or human review path.

The scientific task definition, not token or monetary cost, determines the
required breadth of LLM proposal and critique. Independent calls, alternative
models, multi-agent deliberation, continuation, and full-context coverage MAY be
used whenever they improve candidate diversity, error discovery, or analysis
planning. Model agreement, vote count, call count, and response length remain
proposal-process observations; they do not increase the epistemic class of a
claim.

Use the existing task/run contract to state purpose, required outputs or
coverage, permitted inputs/tools, downstream checks and stopping policy.
Retain actual effective model/run settings, consequential inputs/outputs,
failures and selection history required by the scientific claim. Record
unavailable provider metadata honestly; do not invent reproducibility or add
a new version/hash envelope for each invocation. Preserve existing byte
bindings where they identify actual evidence. Credentials and unnecessary
machine-local details are never scientific provenance.

Provider completion and task completion MUST NOT be conflated. If context was
omitted, output or a chunk set was truncated, planned calls were skipped, or a
declared output schema remains incomplete, the proposal task is incomplete.
The system SHOULD continue, partition, or retry it without economizing away
scientifically required work. If an actual limit prevents completion, the run
records the appropriate resource or execution status and retains safe partial
proposal artifacts; it emits no search-coverage or task-completeness claim.

LLM invocation repeatability is not deterministic scientific replay. A model
may drift or resampling may change its proposal. The authoritative downstream
exact checker, software-conformance path, or versioned numerical analysis must
remain independently replayable without reproducing the LLM output. All
privacy-admitted attempts, rejected alternatives, critiques, and aggregation
choices required by the declared adaptive-selection assessment MUST be retained
rather than saving only the winner. If governed deletion makes that required
history unavailable, the affected coverage or confirmatory claim loses live
eligibility.

A language model MUST NOT:

- declare a TQFT consistent from natural-language inspection;
- promote an approximate equality to an exact one;
- strengthen the logical quantifier or subject/domain scope of a negative result;
- select favorable numerical analyses after seeing results without recording that selection;
- overwrite machine evidence or human review;
- issue an authoritative realization label from a plot or prose summary.

Removal or replacement of the language model MUST leave exact certificate replay
and numerical analysis replay possible from saved artifacts while the required
privacy-admitted evidence remains available; later governed loss changes
availability and live eligibility explicitly.

## 9. Hamiltonian specification and implementation claims

A target-specific realization assessment must identify the interpreted TQFT,
comparison scope and Hamiltonian actually simulated. A well-defined model may
be proposed or studied before a target is chosen; this supplies observations,
not an implicit target-realization claim. The typed names below describe those
responsibilities, not extra records around the current physical-model contract.

The canonical scientific object SHOULD be a declarative Hamiltonian specification containing, as applicable:

- lattice and boundary geometry;
- local Hilbert spaces and gradings;
- local operators and interaction supports;
- coefficients and parameter domains;
- bosonic or fermionic ordering conventions;
- gauge constraints;
- boundary conditions;
- declared microscopic symmetries.

Arbitrary candidate-specific executable code MUST NOT be the only authoritative definition of a model.

### 9.1 Separate implementation propositions

Implementation checking consists of several different propositions:

1. `HAMILTONIAN_SPEC_WELL_FORMED`: types, dimensions, supports, parameters, and constraints are valid.
2. `HAMILTONIAN_SPEC_HERMITIAN`: Hermiticity holds exactly or under an explicitly scoped numerical check.
3. `DECLARED_SYMMETRY_COMMUTES`: the specified symmetry commutator vanishes within a declared scope.
4. `COMPILER_CONFORMS_TO_SPEC`: a compiled representation equals the formal Hamiltonian for specified sizes, geometries, boundary conditions, and conventions.
5. `BACKENDS_AGREE_WITHIN_SCOPE`: independent representations agree on matrices, matrix elements, or spectra for a declared test domain.
6. `SOLVER_OUTPUT_SATISFIES_RESIDUAL_TESTS`: returned eigenstates or tensor-network states meet registered residual and convergence checks.

Each claim MUST state whether it is exact for all allowed instances, exact only for enumerated finite instances, or numerical within a tolerance and scope. Agreement on small systems does not prove compiler correctness for arbitrary system size unless an additional proof establishes that implication.

Implementation propositions use the registered
`IMPLEMENTATION_CONFORMANCE_OUTCOME` rather than borrowing the formal
mathematical or realization-evidence outcome schemes. The conformance record
binds the specification, finite-instance or symbolic scope, checker and
`EvaluationIdentity`, required raw comparisons, and any tolerance policy.

In particular, `COMPILER_CONFORMS_TO_SPEC` MUST name the exact
`HamiltonianSpec` and `CompiledHamiltonian` digests as subjects, bind the
independent conformance checker or inference procedure as its `method_ref`, cite
the `ImplementationConformanceReport` as evidence and as an output of the
referenced implementation-checking `ExecutionRunRecord`, and state the size,
geometry, boundary, parameter, and convention domain. The
`CompiledHamiltonian` and report separately bind the compiler/backend release
and compilation-run provenance as the object under test; compiler identity is
not substituted for checker identity. A conformance claim for one compiled
artifact, report, or scope cannot be attached to another checking run.

Checks SHOULD cover known high-risk details such as periodic-boundary term enumeration, fermionic signs, gauge-sector projection, operator normalization, site ordering, topology, and degenerate-subspace handling.

### 9.2 What implementation conformance does not imply

The following implications are invalid without separate evidence:

```text
correct executable matrix
  != correct transcription of an unstated human intention

implementation conformance
  != numerical convergence

numerical convergence
  != target-TQFT realization

agreement with one observable
  != unique phase identification
```

The canonical Hamiltonian specification is the authoritative definition against which implementation is checked. If the scientific intention was encoded incorrectly, the specification must be superseded and all dependent claims reconsidered.

## 10. Numerical lattice evidence is not exact verification

For a generic lattice model, finite numerical data do not uniquely determine the thermodynamic phase. Reproducible computation can make an analysis repeatable, but it cannot remove the assumptions behind finite-size scaling, sector identification, error models, or the choice of observables.

The project therefore uses the term **numerical evidence assessment**, not `lattice verifier`, for the high-level inference step.

The following conceptual target-comparison dependency map keeps scientific
responsibilities distinct; it is not the current serialized workflow or a
requirement to create one artifact per name. Physical model definition, blind
numerical planning and observations can proceed without target input. The
[actual role and information boundary](design/realization-protocol.md#agent-roles-and-information-boundaries)
keeps target knowledge in the separate comparison stage:

```text
RealizationTargetSpec + HypothesisSetSnapshot
  -> LatticeBackendContract and admission
  -> HamiltonianProposal
  -> HamiltonianAssemblySpec
  -> HamiltonianSpec + HamiltonianInstantiationSpec
       |-> CompilationSpec
       |-> CompiledHamiltonian
       |-> ImplementationConformanceSpec
       |-> ImplementationConformanceReport
              -> ScientificClaim(s) for scoped implementation propositions
  -> NumericalCampaignSpec + ReproducibilityPolicy
  -> NumericalRunSpec
       # binds HamiltonianSpec, actual CompiledHamiltonian digest,
       # and applicable conformance claims
  -> ExecutionRunRecord
  -> RawNumericalRun
  -> ConvergenceAssessment
  -> ObservableEstimate
  -> AnalysisSpec
  -> AnalysisResult
  -> EvidenceAssessment
  -> ScientificClaim (registered realization proposition)
```

- `RawNumericalRun` records what the simulation produced.
- `ExecutionRunRecord` identifies the actual execution, method, environment,
  inputs, outputs, and run status.
- `ImplementationConformanceReport` is evidence for separate scoped claims; its
  mere existence does not admit a run to an authoritative view.
- `ObservableEstimate` records deterministic or stochastic extraction at finite controls.
- `AnalysisResult` records an extrapolation or comparison under one explicit analysis specification.
- `EvidenceAssessment` compares registered analyses and hypotheses.
- The realization `ScientificClaim` states only what those artifacts support within its
  explicit dataset, parameter, analysis-family, hypothesis-set, and evidence
  scope.

Privacy-admitted raw runs and convergence traces are non-lossy evidence
artifacts. Logs,
plots, dashboards and summaries are purpose-specific derived views; they cannot
replace raw evidence and must bind their source digests and omitted content.
LLM work that requires complete source coverage uses retrieval, streaming or
an exhaustive chunk manifest rather than clipping a prompt. Extraction and
analysis remain reproducible after removing any LLM or interactive session that
proposed them.

### 10.1 Realization proposition vocabulary

A generic `realizes` predicate is forbidden. The initial proposition registry
distinguishes finite-observable compatibility, nonzero-gap evidence, intrinsic
topological-order evidence, target-TQFT discrimination within a hypothesis
snapshot, stable-parameter-region evidence, scoped numerical counterevidence,
and an exact lattice-construction theorem. The last belongs to the exact path;
the others remain separate numerical claims. Partial fingerprint agreement MUST
NOT be rendered as a stronger proposition.

### 10.2 Reproducibility and determinism

Each run MUST record the `HamiltonianSpec`, actual `CompiledHamiltonian` digest,
applicable conformance claims, geometry, parameters, numerical controls,
initialization, random seeds when applicable, software versions, convergence
diagnostics, and artifact hashes.

Before admission, a deterministic matcher MUST confirm that every required
conformance claim has the same specification and compiled digest and covers the
run's geometry, parameters, boundary, and conventions. Exploratory runs may be
retained when the admission policy is unmet, but cannot enter the authoritative
realization-evidence view.

Numerical reproducibility means agreement under a declared reproducibility policy, not necessarily bitwise identity. Nondeterministic algorithms and hardware effects MUST be acknowledged. A deterministic analysis program can reproduce the same conditional output while the physical inference remains assumption-dependent.

### 10.3 Observable matching contract

For every observable used as realization evidence, an `ObservableComparisonSpec` MUST state:

```text
observable_definition
target_topological_prediction
lattice_estimator
finite_size_and_numerical_controls
preprocessing
uncertainty_model
extrapolation_models
comparison_metric
equivalence_freedoms
competing_predictions
acceptance_or_abstention_rules
```

Possible comparison freedoms include anyon relabeling,
ground-state-subspace basis changes, fusion-space gauge transformations, and
projective phases. They MUST be optimized or quotiented according to the
`RealizationTargetSpec`, not chosen informally to improve agreement. Orientation
reversal and stacking with invertible phases are distinct target relations by
default; they become equivalences only when the target policy explicitly says
so. Central-charge comparisons MUST distinguish a multiplicative phase, a value
modulo a declared period, and a chosen real lift.

Potential observables include ground-state-sector structure, bulk gaps, local
indistinguishability, estimators of unitary object quantum dimensions and
$`\mathcal D`$, topological entanglement entropy, modular transformations
compared with registered normalized $`\mathcal S`$ and framed/projective
$T$ targets, topological twists, braiding or fusion observables, a
central-charge phase or declared chiral-central-charge lift, quantized
responses, and spin-structure or fermion-parity sectors. No fixed subset is
universally sufficient.

A matching set MUST be justified relative to the competing hypotheses.
Ground-state degeneracy and unitary total quantum dimension $`\mathcal D`$, for
example, may fail to distinguish different TQFTs. Matching a declared
normalized $`\mathcal S`$ and framed/projective $T$ pair also need not
distinguish every inequivalent category. Lack of a measured contradiction is
not unique identification.

### 10.4 Analysis multiverse

Because reasonable analysis choices can change an inference, the system SHOULD
evaluate a registered family of analyses rather than a single favored fit. An
authoritative `TARGET_SUPPORTED_WITHIN_SCOPE` assessment MUST use the minimum
analysis family required by its evidence profile; registering a singleton after
seeing the data does not establish robustness. An `AnalysisFamily` may vary:

- finite-size or bond-dimension windows;
- exponential, power-law, or corrected scaling ansatzes;
- correction terms and priors;
- weighting and covariance models;
- sector assignments;
- preprocessing choices;
- label, basis, and phase alignments;
- treatment of outliers and failed runs.

Every member MUST be represented by an explicit `AnalysisSpec`. The family construction rule and any exclusions MUST be recorded. Analyses chosen after viewing the results MUST be marked `POST_HOC`; they may be scientifically useful but MUST NOT be presented as preregistered confirmation.

The assessment MUST report whether conclusions are robust across the registered family or depend on a narrow choice. It MUST NOT silently select the analysis most favorable to the target.

Observable estimates and analyses derived from shared raw runs MUST retain
their covariance and common dependency structure. An aggregation policy MUST
NOT multiply or count them as independent evidence merely because they are
stored as separate artifacts.

### 10.5 Competing hypotheses and open-world inference

An assessment MUST compare the target against a registered hypothesis set, not merely ask whether the target can fit the data. Relevant alternatives may include:

- other TQFTs sharing the measured fingerprint;
- a symmetry-breaking phase;
- a gapless or critical phase;
- finite-size crossover;
- metastable numerical states;
- numerical or implementation artifacts;
- an unmodeled phase.

The hypothesis-set snapshot is part of the claim scope. `target preferred among hypotheses H` does not mean `target uniquely established in the open world`. Adding a new plausible competitor does not falsify the earlier scoped claim or invalidate its raw data; it means that the claim has not yet been evaluated under the newer hypothesis-set policy.

When the target, competing-hypothesis snapshot, Hamiltonian, parameters,
observables, geometries, stopping rule, analysis choices, or evidence and
aggregation policies were adapted using numerical feedback, the full
candidate/query/policy history, optimization objective, data exposures, attempt
count, selection and stopping rules, and held-out portions required by the
declared assessment MUST be retained subject to privacy admission. Governed
loss of required history removes live confirmatory or coverage eligibility.
Freezing only the final snapshot is post-selection, not preregistration. The
evidence policy MUST label it exploratory unless selective inference or
independent validation data accounts for every adaptive choice. Held-out sizes,
geometries, parameter points, perturbations, or numerical controls are specified
by a versioned evidence profile.

### 10.6 Numerical evidence axes and summaries

Numerical evidence uses separate axes rather than a binary realization flag.

**Evidence direction**

```text
SUPPORTS_TARGET
DISFAVORS_TARGET
MIXED_EVIDENCE
NO_DIRECTIONAL_EVIDENCE
NOT_ASSESSED
```

**Discrimination within the registered hypothesis set**

```text
DISTINGUISHES_TARGET_WITHIN_TESTED_SET
COMPATIBLE_WITH_MULTIPLE_HYPOTHESES
TARGET_NOT_COMPATIBLE
NO_VALID_COMPARISON
NOT_ASSESSED
```

**Robustness to registered analysis choices**

```text
ROBUST_ACROSS_REGISTERED_ANALYSES
ANALYSIS_SENSITIVE
CONFLICTING_ANALYSES
NOT_ASSESSED
```

**Data adequacy**

```text
ADEQUATE_FOR_REGISTERED_PROTOCOL
INSUFFICIENT_DATA
OUT_OF_DOMAIN
INVALID_OR_CORRUPT_DATA
NOT_ASSESSED
```

A versioned aggregation policy MAY derive a user-facing summary such as:

```text
TARGET_SUPPORTED_WITHIN_SCOPE
TARGET_COMPATIBLE_NOT_IDENTIFIED
TARGET_DISFAVORED_WITHIN_SCOPE
CONFLICTING_EVIDENCE
ANALYSIS_SENSITIVE
INCONCLUSIVE
INSUFFICIENT_DATA
OUT_OF_DOMAIN
```

`TARGET_SUPPORTED_WITHIN_SCOPE` MUST require
`direction = SUPPORTS_TARGET`, adequate data under the declared protocol,
robustness across the registered analyses, and discrimination against the
registered alternatives. It MUST still display the dataset, analysis-family,
hypothesis-set, and evidence-profile scope. Every aggregation policy MUST
define and test cross-axis consistency rules; contradictory or unassessed axes
cannot be hidden behind a favorable summary.

The labels `NUMERICALLY_VERIFIED_TQFT` and `PROVED_LATTICE_REALIZATION` MUST NOT be used for generic finite-data inference. If a particular lattice construction has an exact analytic proof, that proof belongs in the exact-claim system as a separate proposition.

Realization records must distinguish a checked construction, its actual
output-to-target relation, finite numerical evidence, and any claimed boundary
or standalone realization. A construction or a partial certificate cannot
stand in for missing physical evidence. Exact obstruction claims retain their
theorem hypotheses and scope; a search miss is not such an obstruction.
Concrete realization record formats and method-specific acceptance profiles
remain to be confirmed under the
[realization design](design/realization-protocol.md). The vocabulary in this
document does not establish their implementation or numerical qualification.

### 10.7 Abstention is required behavior

The system MUST abstain when the available evidence does not support a scoped conclusion. Valid outcomes include `INCONCLUSIVE`, `INSUFFICIENT_DATA`, `ANALYSIS_SENSITIVE`, `CONFLICTING_EVIDENCE`, and `OUT_OF_DOMAIN`.

Abstention is not a software failure. It identifies what remains unknown and SHOULD be accompanied, when possible, by the ambiguities and the next computations with the greatest expected discriminatory value. Such recommendations are proposals, not evidence, until executed.

## 11. Human interpretation of numerical evidence

Humans MAY add a scoped realization assessment, dispute an analysis, introduce a new competing hypothesis, or argue that a protocol is scientifically inadequate. These additions MUST be preserved as separate review or scientific claims with provenance.

Humans MUST NOT relabel a numerical result as exact verification. Conversely, a machine-generated aggregate MUST NOT override a documented scientific dispute. A current view may quarantine the claim or display `CONFLICTING_CLAIMS` while preserving every artifact.

Language models MAY help formulate alternative hypotheses, sensitivity analyses, or next experiments. Each suggestion MUST be converted to a versioned specification and executed by ordinary code before it contributes numerical evidence. Natural-language interpretation alone is not a canonical numerical result.

## 12. Dynamic datasets and claim stability

Test sets, benchmarks, the proposal archive, profile-qualified or refuted catalog snapshots, and competing-hypothesis sets will change. Every result depending on a published collection MUST bind to an immutable collection snapshot. Operational work queues and live catalog views are rebuildable derived views, not mutable scientific datasets.

For a test, benchmark, or other collection whose policy permits membership
changes, adding or excluding an item creates a new snapshot and does not rewrite
an old score or claim. Admitted proposal-archive membership is historical;
temporary staging and every experimental copy are not thereby permanent
scientific records. Preserve the source and selection history needed by the
claim under the existing storage lifecycle. Catalog
snapshots are re-derived from claims and policy rather than hand-edited. In
particular:

- benchmark performance is meaningful only with its benchmark and evaluation-policy versions;
- novelty is meaningful only relative to a catalog and equivalence-policy snapshot;
- numerical discrimination is meaningful only relative to a hypothesis-set snapshot;
- profile membership is meaningful only relative to a profile version;
- a human curation decision does not modify the underlying proof status.

When evidence-bearing dependencies are invalidated, the system MUST mark the
affected claim evidence invalid or under review. When only a policy, profile,
catalog, or hypothesis snapshot changes, the original claim remains valid in
its recorded scope and is marked as not evaluated under the current policy.
Both cases may schedule re-evaluation and MUST retain the historical result.

## 13. Aggregation and human-readable presentation

Top-level status is a derived view, not stored truth. It must identify its
actual subjects, evidence, dependencies, policy and collection scope, exposing
conflicts and unavailable or unevaluated requirements. CORE owns the proposed
[shared view derivation](CORE_MODEL.md#7-view-derivation-rule); it is not a
requirement to install that whole registry/ledger design around current results.

Human-readable pages display the applicable scientific information below.
Missing requirements of the claimed profile remain explicit; unrelated
numerical or product fields need not be manufactured for an exact category:

- proved, disproved, and unresolved propositions;
- subject/domain scope and logical quantifier;
- method and certificate or evidence link;
- mathematical verification profile, method-assurance profile, achieved
  assurance, and verifier or analysis version;
- evidence validity, evidence availability, and current-policy coverage;
- human review and disputes;
- profile frontier;
- lattice implementation-conformance status;
- numerical evidence axes and scope;
- known contradictions and missing checks.

A concise exact summary MAY display separate badges such as
`SphericalFusionCategoryProfile@v1: PROVED` and
`UnitaryFusionCategoryProfile@v1: PROVED`, but each badge links or expands to
the method-assurance profile and achieved route and MUST NOT invent an
unregistered combined profile. A numerical badge may say `Target supported
within tested numerical scope`. No badge may say merely `Verified` without
naming the proposition or registered mathematical and method-assurance
profiles.

## 14. Required system invariants

The following are project-wide invariants:

1. **No unqualified binary verification.** `verified = true` is not a canonical scientific field.
2. **No quantifier escalation.** A presentation counterexample cannot become a global no-go claim.
3. **Proof and refutation are symmetric first-class records.** Both require replayable evidence and explicit scope.
4. **No failure-to-find fallacy.** Missing witnesses, timeouts, and unsupported features are not disproofs.
5. **No numerical-to-exact promotion.** Numerical evidence cannot establish exact categorical consistency.
6. **No implementation-to-realization promotion.** A correctly implemented Hamiltonian is not thereby a realization of the target TQFT.
7. **No silent fallback.** Exact checks cannot silently become approximate; unsupported primitives cannot invoke ad hoc trusted code.
8. **No hidden analysis selection.** Numerical choices, exclusions, and post-hoc decisions are artifacts with provenance.
9. **No manual overwrite.** Humans and language models add claims, reviews, and proposals; they do not mutate machine outcomes.
10. **No silent history rewrite.** Claims, evidence, and dataset snapshots are immutable; corrections use supersession or retraction.
11. **Every current claim is dependency-aware.** Upstream defects can invalidate
    downstream evidence; policy changes can require re-evaluation without
    changing the old scoped claim.
12. **Abstention is valid.** Unknown, unsupported, inconclusive, analysis-sensitive, and conflicting states are expected scientific outputs.
13. **Affirmative admission evidence is required.** Missing, empty, skipped,
    stale, or wrong-identity gate output cannot be treated as passing.
14. **Raw evidence is not a projection.** A log, summary, plot, prompt, or
    bounded view cannot be the sole evidence for a scientific claim.
15. **Real entry paths enforce the contract.** No CLI, API, import, migration,
    report, or database writer may bypass the required scientific gates.

## 15. Illustrative examples

### 15.1 A supplied associator fails

```text
subject:                 CategoricalPresentation P@v1 (kind=FUSION_CATEGORY)
proposition:             supplied F satisfies pentagon
subject_domain_scope:    CONCRETE_PRESENTATION
quantifier_spec:         GROUND
scientific_outcome:      DISPROVED
run_status:              COMPLETED
evidence:                exact nonzero residue and equation indices
```

A separate existence proposition remains on the open frontier unless a
completed registered global method emits an outcome:

```text
subject:                 CompletionProblemSpec C@v1 for
                         CategoricalPresentation R@v1 (kind=BASED_RING)
proposition:             completion satisfies constraints and target profile of C@v1
subject_domain_scope:    DECLARED_COMPLETION_PROBLEM(C@v1)
quantifier_spec:         EXISTS(completion variables in C@v1 exact domains)
current_frontier_view:   no PROVED or DISPROVED claim
```

### 15.2 A category fails a unitary target profile

Exact coherence and modularity predicates may be proved while an exact unitarity
predicate is disproved. The page should report the strongest proved nonunitary
profile and the disproved unitary membership separately. The object is neither
globally `invalid` nor a member of the declared unitary profile.

### 15.3 A lattice candidate matches partial topological data

Suppose finite-size data are compatible with the target's ground-state count
and registered unitary total quantum dimension $`\mathcal D`$, but the same
data are compatible with another TQFT and the requested normalized modular
$`\mathcal S`$ and framed/projective $T$ data have not been extracted. A
valid assessment is:

```text
evidence_direction:  SUPPORTS_TARGET
discrimination:      COMPATIBLE_WITH_MULTIPLE_HYPOTHESES
robustness:          ROBUST_ACROSS_REGISTERED_ANALYSES
data_adequacy:       ADEQUATE_FOR_REGISTERED_PROTOCOL
summary:             TARGET_COMPATIBLE_NOT_IDENTIFIED
```

It is not `TARGET_SUPPORTED_WITHIN_SCOPE` because the measured fingerprint does not distinguish the target from the registered competitor.

### 15.4 Finite-size conclusions depend on the fit

If a positive-gap extrapolation and a gapless extrapolation are both reasonable over the accessible sizes and different registered analysis choices change the conclusion, the result is `ANALYSIS_SENSITIVE` or `INCONCLUSIVE`, not whichever fit has the better-looking plot.

## 16. Policy extension rule

Changes to an accepted scientific meaning, input domain or evidence standard
need explicit qualification and any corresponding contract revision. Existing
status meanings MUST NOT be silently broadened. A new proposal or untrusted
method using current complete-data contracts does not need a new registry,
profile or assurance layer. Refactoring source without changing those meanings
does not itself require schema versions or reminted evidence.

When a new subtlety is discovered, the project SHOULD:

1. record the risk and affected claims;
2. define the missing proposition, scope, or evidence rule;
3. add a regression or adversarial fixture;
4. revise the relevant profile or policy when its scientific meaning changes;
5. re-evaluate actually affected dependent claims;
6. preserve the prior history.

This policy is successful when every scientific conclusion can answer, without relying on prose or authority alone:

> What exact proposition was evaluated, under what quantifiers and assumptions, by which method, with what proof, refutation, numerical evidence, alternatives, uncertainty, review, and versioned scope?
