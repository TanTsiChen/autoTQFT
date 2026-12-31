# Knowledge Base and Scientific Data Governance

**Audience:** scientific-data, API and storage contributors
**Status:** future product-governance design, with current research boundaries
**Purpose:** preserve scientific meaning and recoverable evidence without
requiring a common database, ledger or memory framework for research

[Roadmap](ROADMAP.md#first-matrix-research-release) owns the current research
release. [Status](../STATUS.md) owns implemented capabilities. ADRs 0014,
0015 and 0028--0033 retain their accepted product decisions at their declared
scope; they do not reactivate the retired debug-KB writer. The record vocabulary
in [Core model](CORE_MODEL.md) and transaction design in
[Write protocol](WRITE_PROTOCOL_AND_INTEGRITY.md) are future designs, not
additional envelopes that current research must produce.

<details>
<summary><strong>Contents</strong></summary>

- [1. Purpose](#1-purpose)
- [2. Governing principles](#2-governing-principles)
  - [2.1 Artifacts are immutable; knowledge is revisable](#21-artifacts-are-immutable-knowledge-is-revisable)
  - [2.2 Claims are scoped, not timeless booleans](#22-claims-are-scoped-not-timeless-booleans)
  - [2.3 Exact results and empirical evidence use different semantics](#23-exact-results-and-empirical-evidence-use-different-semantics)
  - [2.4 Presentation is not mathematical identity](#24-presentation-is-not-mathematical-identity)
  - [2.5 Every derived claim is traceable and replayable](#25-every-derived-claim-is-traceable-and-replayable)
  - [2.6 Ambiguity and absence are first-class states and results](#26-ambiguity-and-absence-are-first-class-states-and-results)
  - [2.7 Durable state is not only a prompt, cache, or status narrative](#27-durable-state-is-not-only-a-prompt-cache-or-status-narrative)
- [3. Core logical objects](#3-core-logical-objects)
  - [3.1 Artifact](#31-artifact)
  - [3.2 Scientific entity](#32-scientific-entity)
  - [3.3 Presentation](#33-presentation)
  - [3.4 Claim](#34-claim)
  - [3.5 Event](#35-event)
- [4. Identity, equivalence, and external status](#4-identity-equivalence-and-external-status)
  - [4.1 Three identities must remain distinct](#41-three-identities-must-remain-distinct)
  - [4.2 Typed equivalence relations](#42-typed-equivalence-relations)
  - [4.3 Entity merge and split policy](#43-entity-merge-and-split-policy)
  - [4.4 Three-database status is finite and literature is separate](#44-three-database-status-is-finite-and-literature-is-separate)
- [5. Scientific entity and relation vocabulary](#5-scientific-entity-and-relation-vocabulary)
- [6. Exact labels, numerical assessments, and curated labels](#6-exact-labels-numerical-assessments-and-curated-labels)
  - [6.1 Exact outcomes and derived profile labels](#61-exact-outcomes-and-derived-profile-labels)
  - [6.2 Numerical assessments](#62-numerical-assessments)
  - [6.3 Curated labels](#63-curated-labels)
- [7. Provenance and actor policy](#7-provenance-and-actor-policy)
- [8. Human edits and scientific curation](#8-human-edits-and-scientific-curation)
- [9. Versioning](#9-versioning)
- [10. Dependency graph, revalidation, and invalidation](#10-dependency-graph-revalidation-and-invalidation)
  - [10.1 Explicit dependencies](#101-explicit-dependencies)
  - [10.2 Revalidation triggers](#102-revalidation-triggers)
  - [10.3 State model](#103-state-model)
- [11. Dynamic datasets and snapshots](#11-dynamic-datasets-and-snapshots)
- [12. Refutations, contradictions, and the open frontier](#12-refutations-contradictions-and-the-open-frontier)
  - [12.1 Exact refutation semantics](#121-exact-refutation-semantics)
  - [12.2 Numerical counterevidence](#122-numerical-counterevidence)
  - [12.3 Contradictions](#123-contradictions)
  - [12.4 Open-frontier records](#124-open-frontier-records)
- [13. Materialized views](#13-materialized-views)
- [14. Query and API requirements](#14-query-and-api-requirements)
- [15. Human-readable requirements](#15-human-readable-requirements)
- [16. Experimental connections and future material extension](#16-experimental-connections-and-future-material-extension)
  - [Distinct realization paths](#distinct-realization-paths)
  - [Distinct experiments and claims](#distinct-experiments-and-claims)
  - [Connections the database must preserve](#connections-the-database-must-preserve)
  - [Required scientific outputs](#required-scientific-outputs)
- [17. Minimum governance checks](#17-minimum-governance-checks)
- [18. Non-goals](#18-non-goals)

</details>

## 1. Purpose

Retain what is needed to interpret, check and use scientific results:
the subject, complete data or actual observation, mathematical/physical scope,
evidence, provenance and unresolved limits. Current category research already
does this through its
[scientific owners](ARCHITECTURE.md#one-complete-category-through-the-actual-owners).
Complete positive N/F or N/F/R remains useful when identity is uncomputed.

Category DBs are not the only theory product. The
[package boundary](ARCHITECTURE.md#theory-package-boundary) also preserves
attributed mathematical findings and reusable method source, with assumptions
and evidence strength distinct from category proof and trusted-tool adoption.
The reconstruction study must organize these using necessary existing records
and recoverable source, not activate the future governance platform below.

A future authoritative product may organize immutable artifacts, claims/events
and derived views. Those are logical responsibilities, not mandatory software
layers or a shared memory service for every research system. Implement only
what an actual consumer and selected release need. Experimental connections
remain a scientific objective; Section 16 preserves their distinct subjects
and correspondence requirements without selecting an implementation.

## 2. Governing principles

### 2.1 Artifacts are immutable; knowledge is revisable

Do not overwrite completed category/proof databases or published scientific
records. A correction preserves the original and identifies the changed claim
or evidence. This does not make every draft, failed temporary output, source
checkout or rendered copy a permanent artifact. Apply the existing
[work-unit retention rules](guides/execution.md#close-completed-work-without-retaining-every-working-copy).

### 2.2 Claims are scoped, not timeless booleans

State the subject, proposition, quantifier, assumptions, conventions, checked
domain and evidence. Validity, identity, novelty, physical realization and
release are different claims. A field such as `verified: true`, a model answer
or a successful host session cannot replace the qualified owner's evidence.

### 2.3 Exact results and empirical evidence use different semantics

Keep exact categorical proofs, finite numerical observations, physical
measurements and curated interpretations distinct. Numerical or experimental
evidence can be incomplete or analysis-sensitive; it is not a category proof.
Experimental data additionally need preparation, calibration, conditions,
uncertainty and interpretation evidence. No common confidence score erases
those distinctions.

### 2.4 Presentation is not mathematical identity

Object order, fusion basis, exact field representation and lattice labeling
are presentation choices. Equal fusion rules or modular data need not prove
categorical equivalence. Scope identity to the declared categorical/physical
notion and the actual certificate; an administrative entity ID is not a theorem.

### 2.5 Every derived claim is traceable and replayable

Retain the actual subject, scientific dependencies, producing method/source,
environment where needed, and evidence adequate for the claimed assurance.
The applicable format/validator owns its byte bindings; a new generic claim,
run or engine-release envelope is not needed for ordinary research.

Human arguments and literature imports retain their own reviewed/curated scope,
without fictional executions. Reopening stored evidence, rerunning an engine
and independently checking its mathematics are different operations. State
which is available. Unavailable evidence cannot be reported as replayed.

### 2.6 Ambiguity and absence are first-class states and results

Unsupported input, missing data, interrupted execution, resource exhaustion,
unresolved algebra and conflicting evidence remain explicit nonresults at the
appropriate stage. Failure to find a witness or lattice model is not
nonexistence. A failed presentation does not refute every completion of N.

### 2.7 Durable state is not only a prompt, cache, or status narrative

Session context, explanatory prose, logs and progress state cannot grant
scientific authority. Preserve necessary original evidence and recoverable
actual source, not every working copy. A selected experiment must retain its
attempt denominator, failures and selection history sufficiently to interpret
its conclusions; that does not mandate an all-session memory system.

A summary or projection must disclose its source and omitted information
where those affect the claim. Use full data for a full-data conclusion.
Rebuildable views and temporary staging follow their owners' lifecycle;
losing the sole required evidence is different from deleting a cache.
Do not add hashes of current code, method statements, display text or every
intermediate to enforce this distinction.

## 3. Core logical objects

The future [core vocabulary](CORE_MODEL.md#1-authority-and-extension) owns
shared record fields and statuses. This document owns their governance meaning,
not a second registry.

### 3.1 Artifact

A retained artifact contains the actual scientific payload. Its selected
format supplies necessary identity, schema, provenance and integrity bindings.
The future generic artifact proposal is in
[Core model](CORE_MODEL.md#4-canonical-artifact-type-names); it is not a
requirement to wrap every current candidate, diagnostic or source file.
A digest identifies bytes, not mathematical truth or an abstract category.

### 3.2 Scientific entity

A future entity groups scoped presentations and claims about a ring, category,
TQFT, model, numerical study, experiment or material. Creating or merging its
administrative handle cannot establish equivalence.

### 3.3 Presentation

Preserve relevant object order, fusion bases, duality/orientation, field and
embedding, normalization, physical structure and lattice conventions.
Categorical data and a typed physical TQFT are not interchangeable; use
[Theory and realization contracts](THEORY_AND_REALIZATION_CONTRACTS.md).
A claimed relabeling, gauge/field transport or Hamiltonian rewrite needs its
own exact conditions and evidence.

### 3.4 Claim

Use the current scientific owner's receipt/result for current research.
A future generic claim uses the
[core claim envelope](CORE_MODEL.md#2-canonical-claim-envelope) and its separate
proposition and epistemic classes. Evidence validity, availability, lifecycle
and current-policy coverage must not be conflated or edited into one verdict.

### 3.5 Event

For a selected product ledger, an event records an actor, affected records,
reason and evidence for registration, correction, review, supersession,
retraction, admission or administrative action. It does not duplicate the
payload it refers to. The [write owner](WRITE_PROTOCOL_AND_INTEGRITY.md)
defines atomicity and ordering if that product protocol is adopted.
Ordinary development uses Git and the existing task/experiment records;
there is no additional event-publication prerequisite.

## 4. Identity, equivalence, and external status

ADRs 0016 and the equivalence designs retain their declared catalogue scopes.
They do not establish a practical general high-rank/multiplicity classifier.

### 4.1 Three identities must remain distinct

Distinguish byte identity, checked presentation transformations and the selected
mathematical/physical equivalence. Incomplete identity stays unknown: retain a
complete valid presentation without forced merging or a distinctness claim.

### 4.2 Typed equivalence relations

State the actual relation: based-ring isomorphism, tensor/braided equivalence,
gauge change, Morita/Witt relation, mirror/reversal, shared modular data or a
physical phase relation. Preserve its domain, direction, transitivity and
assurance. A query cannot promote a weaker relation to a stronger one.

### 4.3 Entity merge and split policy

Do not destructively merge evidence. A future alias/partition view follows
checked equivalence evidence and remains revisable when contrary evidence
appears, without erasing the original presentations.

### 4.4 Three-database status is finite and literature is separate

`THREE_DATABASE_UNMATCHED` names the authenticated AnyonWiki, GHY and finite-Kac
snapshots, applicable reference roles, exact comparison profile and complete
terminal dispositions at a stated time. Own-canon identity is a separate fact.
Scoped comparisons remain useful before this complete-union claim is available.

Literature is outside that finite denominator. A source-bound literature
identification can be curated or proved at its actual scope; a search miss
does not prove novelty. Neither an unmatched snapshot nor the three-database
label means “new to mathematics.” External records must not seed a source-blind
proposal/comparison claim.

## 5. Scientific entity and relation vocabulary

Use the [core vocabulary](CORE_MODEL.md) and the owning mathematical/physical
contracts, not another relation registry here. Construction, dependency,
equivalence, evidence, membership and supersession relations preserve their
domains and required proof. A claim that a ring admits some braiding has an
existential completion scope; one supplied checked R proves a particular
braided structure. Missing or failed R does not prove no braiding exists.

## 6. Exact labels, numerical assessments, and curated labels

### 6.1 Exact outcomes and derived profile labels

Current receipts retain their exact profile and typed outcome.
`DISPROVED` requires bound exact failure/obstruction evidence at the stated
quantifier; invalid input, timeout and unsupported execution are not that
mathematical negative. Current `unresolved` operational outcomes must not be
silently converted to a formal product `PROFILE_UNRESOLVED` claim.

Future product labels follow the core model's
[outcome schemes](CORE_MODEL.md#22-outcome-schemes) and
[view derivation rule](CORE_MODEL.md#7-view-derivation-rule).
They require complete profile evidence and [selected assurance](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md#5-assurance-and-independence-levels),
not an unregistered friendly combination or an inferred verdict from missing records.

### 6.2 Numerical assessments

Preserve raw run, observable extraction, analysis and scoped assessment.
Direction, discrimination, robustness and data adequacy are separate meanings;
a derived target-support summary remains conditional on the finite evidence,
controls, alternatives and target specification. Numerical-owner contracts
define current fields. Future shared vocabulary does not replace their APIs
or turn an assessment into an exact realization proof.

### 6.3 Curated labels

Names, literature matches, relevance and publication-novelty assessments retain
their provenance and review scope. Distinguish them from exact and numerical
evidence; changing a display label cannot change the underlying proof subject.

## 7. Provenance and actor policy

Record actual human, deterministic, stochastic, agent and external-source
contributions as needed to interpret the scientific claim. In a consequential
proposal comparison, retain the allowed information, actual model/method,
attempts including failures/duplicates, and selection history; a final winner
alone cannot establish unbiased yield or superiority. Unfinished work remains
unfinished. Declared tool isolation alone does not prove source blindness.

LLM involvement and agreement are not mathematical evidence. Generated
experimental code cannot approve itself; adopting it into a trusted kernel
requires the same scoped scientific review and qualification as other code.
Model/provider drift or inability to repeat a stochastic proposal does not
invalidate a downstream independent exact proof.

Imported science preserves citation, source version/access, license and actual
transformations. Do not replace original source bytes with a transcription.
Credentials, private endpoints and restricted inputs obey the
[privacy policy](PRIVACY_AND_INFORMATION_POLICY.md); provenance is not
permission to publish secrets or duplicate local credential/configuration files.

## 8. Human edits and scientific curation

Corrections of completed scientific records preserve the original subject,
evidence and affected dependencies. Keep three authorities separate:

- **Rule/contract level:** the scientific lead's human gate decides released
  scientific rules and equivalence conventions.
- **Entry level:** exact verdict/admission follows qualified released rules
  and evidence, not a human or LLM overriding an individual verdict.
  A correction or re-identification uses the applicable scientific process.
- **Administrative:** an authorized operator handles legal/privacy/security
  deletion, retaining a tombstone and dependency impact where permitted.

External contributions follow the same rules; the scientific lead retains
final review/merge authority. No quorum or reviewer board is introduced.
Human annotations, arguments and curation remain separately attributed;
they cannot be edited into machine-proved claims. Repository commits and PRs
follow [repository governance](REPOSITORY_GOVERNANCE.md), not the proposed
knowledge-ledger transaction protocol.

## 9. Versioning

Keep changes of schema, mathematical profile, implementation, analysis,
evaluation dataset and product policy distinguishable. They do not all need a
new version/envelope for an ordinary refactor. Preserve an original completed
result; when needed packaging changes, perform a scoped one-time conversion
and check complete values, proof subjects and affected consumers.

Producing Git revisions and necessary recoverable environments can support
historical replay. Do not retain every old runtime path, compatibility layer,
expanded checkout or require equality with today's code. Missing evidence
remains unavailable, with its effect on the claim explicit; a historic asserted
outcome is not proof that replay is still possible.

## 10. Dependency graph, revalidation, and invalidation

### 10.1 Explicit dependencies

Keep the direct scientific dependencies required to bind a result to its
actual input, theorem premises, field/basis, method and evidence.
Existing records already supply many such relations. A common mutable graph,
version lock or second dependency registry is not a research prerequisite.

### 10.2 Revalidation triggers

Investigate demonstrated engine errors, corrected evidence or premises,
semantic migrations, changed identity assertions and relevant analysis/gold
corrections at their affected scope. A newly selected product policy can require
new evaluation for that view. A source refactor, display edit or new version
alone does not require reminting or re-proving completed data.

### 10.3 State model

Separate the original conclusion, evidence validity/availability, current-policy
coverage and any revalidation job. A failed or interrupted job supplies no
contradiction or refutation. Corrections propagate by actual scientific
dependency: a display alias is not an F-symbol change. Retain conflicting
evidence and the reason for any preferred view rather than silently erasing it.

## 11. Dynamic datasets and snapshots

A selected published benchmark/catalogue names its actual members, roles,
inclusion criteria, evidence, exposure history and applicable comparison/view
policy. Historical scientific scores stay bound to their real denominator.
Conformance controls, bug regressions, search evaluations, proposal archives,
operational queues and numerical corpora serve different purposes.

Retain failures and duplicates needed for a claimed experiment. A registered
entry in an authoritative permanent archive is governed by that archive's
policy; this does not register every temporary research file permanently.
Ordinary test runs, staging and replaced source copies follow the existing
storage lifecycle. Corrections of scientific fixtures remain recoverable in
their evidence/history context, without perpetual current test compatibility.

Public mathematical assurance and protected search-generalization evaluations
have different access needs. Known benchmark exposure cannot be relabelled
independent discovery. New evaluation questions use their actual data,
exposure and policy; they do not invalidate unrelated exact proofs.

## 12. Refutations, contradictions, and the open frontier

### 12.1 Exact refutation semantics

State what is ruled out: a ring violating associativity, one supplied F/R presentation or
all solutions of a specified complete system under named assumptions.
A failed ansatz is not nonexistence; an obstruction needs its checked scope.

### 12.2 Numerical counterevidence

Finite data can disfavor a hypothesis under a named analysis and alternatives.
It cannot refute all thermodynamic-limit realizations without a separate
justified implication. Keep exact `DISPROVED` and empirical counterevidence
distinct.

### 12.3 Contradictions

Keep conflicting claims and their actual evidence visible until resolved.
A product view may select by a declared policy, not conceal the conflict.

### 12.4 Open-frontier records

Preserve useful unanswered questions, actual attempts, evidence and next
scientific choices. Existing task/research records suffice unless a concrete
consumer demonstrates another need. Neither an open question nor historical
research requires a separate frontier/memory service.

## 13. Materialized views

A view is a rebuildable selection or rendering of original evidence, with its
actual query, scope and policy/cutoff where relevant. It cannot grant a stronger
claim or erase alternatives. Current readers need not generate generic
projection artifacts, digests and versioned envelopes for each display.
Future product snapshots follow the selected
[write/publication contract](WRITE_PROTOCOL_AND_INTEGRITY.md#5-snapshot-publication).

## 14. Query and API requirements

Choose APIs for actual consumers: exact category/proof reads, scoped identity,
construction information and honest missing/unsupported states. Retain complete
exact values and original evidence; a rendered summary is not canonical data.
Future product APIs may add historical-cutoff, dependency, dataset and
experiment-facing queries when selected. This catalogue of potential queries
does not block current research or prescribe a graph engine.

## 15. Human-readable requirements

Make the scientific subject, complete profile, evidence, provenance, limits,
alternatives and unresolved questions inspectable. Distinguish exact,
numerical, experimental and curated meanings. Show actual units/conventions,
coverage and missing required evidence for the claim, not every proposed core
field on every page. Editing prose must not change an immutable proof subject.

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

Before a scientific claim enters a selected authoritative product view, establish
its exact subject/scope, supporting and contrary evidence, provenance and direct
dependencies; distinguish the actual exact/numerical/curated outcome from
availability, policy coverage and unresolved alternatives. Check the actual
publication, privacy and authorization requirements of that selected surface.

A future product that adopts generic `EvaluationIdentity`/`AcceptanceRecord`
or ledger protocols must satisfy those contracts. The current research release
does not require them around its already qualified category/proof readers.
Exploratory work may remain useful and inspectable without product admission;
a complete original proof does not lose its scientific meaning because no
product view has been activated.

## 18. Non-goals

This design does not require a universal category canonical form, resolution of
every equivalence/contradiction, a deterministic classifier for all numerical
lattice data, a fixed benchmark, or a particular database/graph technology.
It does not require common software architecture or memory systems for the
three research roles, hashes of every temporary object, unlimited source/data
copies, or permanent runtime compatibility with old experiments.

The goal is scientifically interpretable, recoverable evidence and honest
current conclusions through the simplest adequate implementation.
